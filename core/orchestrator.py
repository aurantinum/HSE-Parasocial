import asyncio
from PyQt6.QtCore import QThread, pyqtSignal
from core.scrapers.tiktok_bot import TikTokBot
from core.scrapers.instagram_bot import InstagramBot
from core.scrapers.youtube_bot import YouTubeBot
from core.scrapers.base_scraper import StopBotException
from database.models import Persona

BOT_REGISTRY = {
    "TikTok": TikTokBot,
    "Instagram": InstagramBot,
    "YouTube": YouTubeBot
}

class BotWorker(QThread):
    status_update = pyqtSignal(int, str)
    bot_finished = pyqtSignal(int)
    data_scraped = pyqtSignal(int, dict) 
    clear_terminal = pyqtSignal()

    def __init__(self, persona: Persona, run_mode: str):
        super().__init__()
        self.persona = persona
        self.run_mode = run_mode
        self.is_running = True
        self.active_bot = None

    def run(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(self.run_async())
        finally:
            loop.close()

    async def run_async(self):
        platforms = self.persona.get_platforms()
        if not platforms:
            self.emit_status(self.persona.id, "Error: No target platforms selected.")
            self.bot_finished.emit(self.persona.id)
            return

        target = platforms[0]
        
        # Instantiate the correct bot dynamically
        bot_class = BOT_REGISTRY.get(target)
        
        if not bot_class:
            self.emit_status(self.persona.id, f"Error: Unsupported platform '{target}'.")
            self.bot_finished.emit(self.persona.id)
            return
            
        self.active_bot = bot_class(self.persona, self.emit_status)
            
        if self.active_bot:
            try:
                await self.active_bot.start()
                
                if self.run_mode == "setup":
                    await self.active_bot.go_to_setup()
                    self.emit_status(self.persona.id, "Setup Mode: Awaiting manual login...")
                    while self.is_running:
                        await asyncio.sleep(1)
                else:
                    await self.active_bot.navigate_to_feed()
                    while self.is_running:
                        await self.active_bot.human_scroll()
                        for _ in range(10):
                            if not self.is_running: break
                            await asyncio.sleep(0.5)
                            
            except StopBotException:
                self.emit_status(self.persona.id, "Deactivated by user.")
            except Exception as e:
                self.emit_status(self.persona.id, "Browser Closed / Crashed.")
            finally:
                if self.active_bot:
                    await self.active_bot.stop()
                    self.emit_status(self.persona.id, "Idle")
                self.bot_finished.emit(self.persona.id)

    def emit_status(self, persona_id: int, message: str):
        self.status_update.emit(persona_id, message)

    def stop(self):
        self.is_running = False
        if self.active_bot: self.active_bot.is_running = False 
        self.emit_status(self.persona.id, "Terminating instantly...")