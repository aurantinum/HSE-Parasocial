from core.scrapers.base_scraper import BaseScraper

class TikTokBot(BaseScraper):
    def __init__(self, persona, status_callback=None, data_callback=None, clear_callback=None):
        super().__init__(persona, status_callback, data_callback, clear_callback)
        self.platform_name = "TikTok"
        self.base_url = "https://www.tiktok.com/"
        self.feed_url = "https://www.tiktok.com/foryou"
        self.feed_keyword = "foryou"