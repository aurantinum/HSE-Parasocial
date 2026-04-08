import os
import random
import asyncio
import math
import nodriver as uc
import nodriver.cdp.input_ as input_cdp
from database.models import Persona

class StopBotException(Exception): 
    pass

class BaseScraper:
    def __init__(self, persona: Persona, status_callback=None, data_callback=None, clear_callback=None):
        self.persona = persona
        self.settings = persona.get_advanced_settings()
        self.status_callback = status_callback
        self.data_callback = data_callback
        self.clear_callback = clear_callback
        self.browser = None
        self.page = None
        self.is_running = True 
        
        # Platform Attributes (To be overridden by children)
        self.platform_name = "Generic"
        self.base_url = ""
        self.feed_url = ""
        self.feed_keyword = ""
        
        self.profile_dir = os.path.abspath(f"data/profiles/persona_{self.persona.id}")
        os.makedirs(self.profile_dir, exist_ok=True)

    def report_status(self, message: str):
        if self.status_callback:
            self.status_callback(self.persona.id, message)

    def report_data(self, data: dict):
        if self.data_callback:
            self.data_callback(self.persona.id, data)

    def check_running(self):
        if not self.is_running:
            raise StopBotException()

    async def start(self):
        self.report_status("Initializing Hyper-Stealth Nodriver...")
        base_widths = [1366, 1440, 1600, 1920]
        base_heights = [768, 900, 1050, 1080]
        w = random.choice(base_widths) + random.randint(-20, 20)
        h = random.choice(base_heights) + random.randint(-20, 20)

        args = [
            "--disable-blink-features=AutomationControlled",
            "--disable-infobars",
            "--no-sandbox",
            f"--window-size={w},{h}",
            "--disable-features=IsolateOrigins,site-per-process",
            "--disable-site-isolation-trials"
        ]
        
        if self.settings.get("proxy"):
            args.append(f"--proxy-server={self.settings['proxy']}")

        is_headless = self.settings.get("headless", False)

        self.browser = await uc.start(
            user_data_dir=self.profile_dir,
            headless=is_headless,
            browser_args=args
        )

        self.page = self.browser.main_tab
        
        spoof_js = """
        const originalFillText = CanvasRenderingContext2D.prototype.fillText;
        CanvasRenderingContext2D.prototype.fillText = function(text, x, y, maxWidth) {
            let noiseX = Math.random() * 0.001;
            let noiseY = Math.random() * 0.001;
            return originalFillText.apply(this, [text, x + noiseX, y + noiseY, maxWidth]);
        };
        Object.defineProperty(navigator, 'deviceMemory', {get: () => 8});
        Object.defineProperty(navigator, 'hardwareConcurrency', {get: () => 8});
        """
        await self.page.evaluate(spoof_js)
        self.report_status("Stealth browser started successfully.")

    async def stop(self):
        try:
            if self.browser:
                self.browser.stop()
        except Exception:
            pass 

    async def human_delay(self, min_seconds: float = 1.0, max_seconds: float = 4.0):
        target_time = random.uniform(min_seconds, max_seconds)
        elapsed = 0.0
        while elapsed < target_time:
            self.check_running()
            await asyncio.sleep(0.1)
            elapsed += 0.1

    async def simulate_human_mouse_move(self, element=None, target_page=None, random_hover=False):
        self.check_running()
        page = target_page or self.page
        try:
            if random_hover:
                target_x = random.randint(300, 900)
                target_y = random.randint(200, 600)
            elif element:
                pos = await element.get_position()
                target_x = pos[0] + random.randint(1, 5)
                target_y = pos[1] + random.randint(1, 5)
            else:
                return

            start_x = target_x - random.randint(100, 300)
            start_y = target_y - random.randint(50, 200)
            
            steps = random.randint(15, 25)
            for i in range(steps):
                self.check_running()
                t = i / steps
                ease_t = t * t * (3 - 2 * t) 
                wobble = math.sin(t * math.pi) * random.randint(-5, 5)
                curr_x = start_x + (target_x - start_x) * ease_t + wobble
                curr_y = start_y + (target_y - start_y) * ease_t + wobble
                await page.mouse.move(curr_x, curr_y)
                await asyncio.sleep(random.uniform(0.01, 0.03))
        except Exception:
            pass 

    # Webstie Navigation Methods
    async def go_to_setup(self):
        self.report_status(f"Opening {self.platform_name} for manual setup...")
        await self.page.get(self.base_url)
        await self.human_delay(2, 4)

    async def navigate_to_feed(self):
        self.report_status("Checking current page...")
        try:
            current_url = await self.page.evaluate("window.location.href")
        except Exception:
            current_url = ""
            
        if self.feed_keyword not in current_url:
            self.report_status(f"Routing to {self.platform_name} Feed...")
            await self.page.get(self.feed_url)
            await self.human_delay(4, 7)
            
        self.report_status(f"Watching {self.platform_name} Feed...")

    async def extract_context(self):
        return {"author": "Unknown", "description": "None", "music": "Unknown", "comments": []}

    async def human_scroll(self, amount: int = None):
        if self.clear_callback:
            self.clear_callback()
            
        watch_time = 10.0
        self.report_status(f"Watching video for {int(watch_time)} seconds...")
        
        try:
            scraped_data = await self.extract_context()
            self.report_data(scraped_data)
        except Exception as e:
            self.report_status(f"Scrape Error: {e}")
        
        elapsed = 0.0
        while elapsed < watch_time:
            self.check_running() 
            await asyncio.sleep(0.5) 
            elapsed += 0.5
            if random.random() < 0.05:
                await self.simulate_human_mouse_move(random_hover=True)

        self.report_status("Scrolling to next video...")
        self.check_running()
        
        try:
            await self.page.send(input_cdp.dispatch_mouse_event(
                type_="mouseWheel",
                x=random.randint(400, 800), 
                y=random.randint(300, 500), 
                delta_x=0,
                delta_y=random.randint(600, 1000) 
            ))
        except Exception:
            await self.page.evaluate("window.scrollBy(0, window.innerHeight);")
            
        await self.human_delay(0.5, 1.5)