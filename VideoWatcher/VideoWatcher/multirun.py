import os
import json
import pathlib
import multiprocessing as mp
from datetime import datetime, timezone

# Import your runner from watcher_shorts.py
from ytshortswatcher import run_shorts_branching, PolicyConfig

LOG_DIR = pathlib.Path("logs")
LOG_DIR.mkdir(exist_ok=True)

def utc_run_id():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%M%SZ")

def client_worker(client_id: int, steps: int, headless: bool, locale: str):
    run_id = f"{utc_run_id()}_client{client_id:02d}"

    profile_dir = f"profiles/profile_client{client_id:02d}"

    # Per-client log files by environment variables (simple + avoids refactor)
    # We'll write them into watcher_shorts.py using os.getenv fallbacks (see below).
    os.environ["YT_WATCH_LOG"] = str(LOG_DIR / f"client{client_id:02d}_watch.jsonl")
    os.environ["YT_RECS_LOG"]  = str(LOG_DIR / f"client{client_id:02d}_recs.jsonl")

    # Optional: slightly different policies per client (e.g., different skip/like behavior)
    policy = PolicyConfig()

    run_shorts_branching(
        run_id=run_id,
        steps=steps,
        headless=headless,
        profile_dir=profile_dir,
        locale=locale,
        policy=policy,
    )

def run_many(num_clients: int = 4, steps: int = 60, headless: bool = True, locale: str = "en-US"):
    ctx = mp.get_context("spawn")  # safer on Windows/macOS
    procs = []

    for cid in range(1, num_clients + 1):
        p = ctx.Process(target=client_worker, args=(cid, steps, headless, locale), daemon=False)
        p.start()
        procs.append(p)

    for p in procs:
        p.join()

if __name__ == "__main__":
    run_many(num_clients=4, steps=60, headless=True, locale="en-US")
