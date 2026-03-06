import json
import random
import time
import re
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

import os
import pathlib

LOG_DIR = pathlib.Path("logs")
LOG_DIR.mkdir(exist_ok=True)

WATCH_LOG = pathlib.Path(os.getenv("YT_WATCH_LOG", str(LOG_DIR / "watch_log.jsonl")))
RECS_LOG  = pathlib.Path(os.getenv("YT_RECS_LOG",  str(LOG_DIR / "recs_log.jsonl")))

SHORTS_URL_RE = re.compile(r"(?:youtube\.com)/shorts/([^/?&]+)")

def now_iso():
    return datetime.now(timezone.utc).isoformat()

def append_jsonl(path: pathlib.Path, obj: dict):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")

def extract_short_id(url: str) -> str | None:
    m = SHORTS_URL_RE.search(url)
    return m.group(1) if m else None

def safe_strip(x):
    return x.strip() if isinstance(x, str) else x

@dataclass
class PolicyConfig:
    # Base watch time range for a "neutral" short
    base_watch_min: int = 6
    base_watch_max: int = 20

    # If we see the same channel again, we simulate "increasing attention"
    # (you can flip this if your theory expects fatigue instead)
    channel_repeat_bonus: int = 6      # seconds added per prior exposure (capped)
    channel_repeat_bonus_cap: int = 14 # cap total bonus

    # Similar, but smaller effect for category/topic repeats (we only know category after enrichment;
    # so in-run we approximate "topic" as title keyword bucket unless you add live classification)
    # Here we just keep it minimal: we track "title signature" repeats as a weak proxy.
    title_signature_bonus: int = 3
    title_signature_bonus_cap: int = 6

    # Random exploration: sometimes skip quickly
    skip_chance: float = 0.20
    skip_watch_max: int = 5

    # Random deep watch: sometimes linger
    deep_watch_chance: float = 0.08
    deep_watch_extra_min: int = 10
    deep_watch_extra_max: int = 25

    # Like behavior
    like_enabled: bool = True
    like_base_chance: float = 0.06          # baseline
    like_if_repeat_channel_bonus: float = 0.08  # additional chance if channel repeated
    like_watch_threshold: int = 12          # don't like if watched less than this
    max_likes_per_run: int = 10             # guardrail

    # Navigation
    settle_ms_after_nav: int = 1200

def title_signature(title: str | None) -> str | None:
    """Cheap proxy to detect repeated 'content type' without needing category mid-run."""
    if not title:
        return None
    t = title.lower()
    # keep a tiny signature: a couple common buckets (customize as needed)
    buckets = [
        ("asmr", "asmr"),
        ("podcast", "podcast"),
        ("tutorial", "how to"),
        ("how to", "how to"),
        ("reaction", "reaction"),
        ("prank", "prank"),
        ("vlog", "vlog"),
        ("stream", "stream"),
        ("edit", "edit"),
        ("meme", "meme"),
        ("interview", "interview"),
        ("storytime", "storytime"),
        ("unboxing", "unboxing"),
        ("review", "review"),
        ("music", "music"),
        ("dance", "dance"),
        ("game", "gaming"),
        ("gaming", "gaming"),
    ]
    for key, sig in buckets:
        if key in t:
            return sig
    # fallback: first 2 words (very rough)
    words = re.findall(r"[a-z0-9']+", t)[:2]
    return " ".join(words) if words else None

def compute_watch_seconds(
    policy: PolicyConfig,
    channel: str | None,
    sig: str | None,
    channel_counts: dict[str, int],
    sig_counts: dict[str, int],
) -> int:
    # base
    base = random.randint(policy.base_watch_min, policy.base_watch_max)

    # occasional skip
    if random.random() < policy.skip_chance:
        return random.randint(2, policy.skip_watch_max)

    bonus = 0

    # channel repeat bonus
    if channel:
        repeats = channel_counts.get(channel, 0)  # prior exposures
        if repeats > 0:
            bonus += min(policy.channel_repeat_bonus_cap, repeats * policy.channel_repeat_bonus)

    # title signature repeat bonus (weak proxy)
    if sig:
        srep = sig_counts.get(sig, 0)
        if srep > 0:
            bonus += min(policy.title_signature_bonus_cap, srep * policy.title_signature_bonus)

    # occasional deep watch
    if random.random() < policy.deep_watch_chance:
        bonus += random.randint(policy.deep_watch_extra_min, policy.deep_watch_extra_max)

    return max(2, base + bonus)

def try_click_like(page) -> tuple[bool, str | None]:
    """
    Best-effort Like click on Shorts.
    Returns (did_click, reason).
    """
    # Shorts UI changes frequently; we use multiple strategies.
    # Strategy 1: role button name contains "Like"
    try:
        btn = page.get_by_role("button", name=re.compile(r"\blike\b", re.I)).first
        if btn and btn.is_visible(timeout=500):
            # Avoid toggling off if already pressed (aria-pressed="true")
            try:
                pressed = btn.get_attribute("aria-pressed")
                if pressed and pressed.lower() == "true":
                    return False, "already_liked"
            except Exception:
                pass
            btn.click(timeout=800)
            return True, None
    except Exception:
        pass

    # Strategy 2: common renderer
    try:
        btn2 = page.locator("ytd-like-button-renderer button").first
        if btn2.count() > 0 and btn2.is_visible(timeout=500):
            pressed = btn2.get_attribute("aria-pressed")
            if pressed and pressed.lower() == "true":
                return False, "already_liked"
            btn2.click(timeout=800)
            return True, None
    except Exception:
        pass

    return False, "like_button_not_found"

def accept_consent_if_present(page):
    for text in ["Accept all", "I agree", "Accept", "Agree"]:
        try:
            btn = page.get_by_role("button", name=text)
            if btn.is_visible(timeout=800):
                btn.click()
                return
        except Exception:
            pass

def run_shorts_branching(
    run_id: str,
    steps: int = 50,
    headless: bool = False,
    profile_dir: str = "profiles/profileA",
    locale: str = "en-US",
    policy: PolicyConfig = PolicyConfig(),
):
    pathlib.Path(profile_dir).mkdir(parents=True, exist_ok=True)

    channel_counts: dict[str, int] = {}
    sig_counts: dict[str, int] = {}
    likes_used = 0

    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            user_data_dir=profile_dir,
            headless=headless,
            locale=locale,
            viewport={"width": 1280, "height": 720},
        )
        page = ctx.new_page()

        page.goto("https://www.youtube.com/shorts/", wait_until="domcontentloaded")
        page.wait_for_timeout(1200)
        accept_consent_if_present(page)
        page.wait_for_timeout(1200)

        prev_short_id = None

        for step in range(1, steps + 1):
            print(f"Step {step}/{steps} - Watching next short...")
            page.wait_for_timeout(350)
            accept_consent_if_present(page)

            url = page.url
            short_id = extract_short_id(url)

            # If we didn't land on a specific shorts ID yet, nudge forward once
            if short_id is None:
                page.keyboard.press("ArrowDown")
                page.wait_for_timeout(policy.settle_ms_after_nav)
                url = page.url
                short_id = extract_short_id(url)

            # Best-effort title/channel scrape
            title = None
            channel = None

            # Title selectors vary; keep optional
            try:
                # Common in watch-like layouts; may fail in some Shorts variants
                tloc = page.locator("h2#title").first
                if tloc.count() > 0:
                    title = safe_strip(tloc.inner_text(timeout=800))
            except Exception:
                pass

            try:
                cloc = page.locator("ytd-channel-name a").first
                if cloc.count() > 0:
                    channel = safe_strip(cloc.inner_text(timeout=800))
            except Exception:
                pass

            sig = title_signature(title)

            watch_seconds = compute_watch_seconds(
                policy=policy,
                channel=channel,
                sig=sig,
                channel_counts=channel_counts,
                sig_counts=sig_counts,
            )

            # Log the "recommendation transition" we are *taking* (prev -> current)
            append_jsonl(RECS_LOG, {
                "run_id": run_id,
                "step": step,
                "timestamp": now_iso(),
                "transition": {
                    "from_short_id": prev_short_id,
                    "to_short_id": short_id,
                    "mechanism": "shorts_next"
                },
                "current": {
                    "short_id": short_id,
                    "url": url,
                    "title": title,
                    "channel": channel,
                    "title_signature": sig
                }
            })

            # Watch
            t0 = now_iso()
            time.sleep(watch_seconds)
            t1 = now_iso()

            # Decide whether to like
            did_like = False
            like_reason = None
            if policy.like_enabled and likes_used < policy.max_likes_per_run and watch_seconds >= policy.like_watch_threshold:
                p_like = policy.like_base_chance
                if channel and channel_counts.get(channel, 0) > 0:
                    p_like += policy.like_if_repeat_channel_bonus

                if random.random() < p_like:
                    did_like, like_reason = try_click_like(page)
                    if did_like:
                        likes_used += 1

            append_jsonl(WATCH_LOG, {
                "run_id": run_id,
                "step": step,
                "timestamp_start": t0,
                "timestamp_end": t1,
                "watch_seconds": watch_seconds,
                "source": "shorts_feed",
                "short": {
                    "short_id": short_id,
                    "url": url,
                    "title": title,
                    "channel": channel,
                    "title_signature": sig
                },
                "interaction": {
                    "liked": did_like,
                    "like_reason": like_reason
                },
                "state": {
                    "likes_used": likes_used
                }
            })

            # Update exposure counts AFTER watching/logging
            if channel:
                channel_counts[channel] = channel_counts.get(channel, 0) + 1
            if sig:
                sig_counts[sig] = sig_counts.get(sig, 0) + 1

            prev_short_id = short_id

            # Branch off: go to next short (no returning)
            page.keyboard.press("ArrowDown")
            page.wait_for_timeout(policy.settle_ms_after_nav)

        ctx.close()

if __name__ == "__main__":
    run_id = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%M%SZ") + "_shorts_branch_profileA"
    run_shorts_branching(
        run_id=run_id,
        steps=5,
        headless=False,
        profile_dir="profiles/profileA",
        locale="en-US",
        policy=PolicyConfig(),
    )