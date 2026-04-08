from core.scrapers.base_scraper import BaseScraper

class InstagramBot(BaseScraper):
    def __init__(self, persona, status_callback=None, data_callback=None, clear_callback=None):
        super().__init__(persona, status_callback, data_callback, clear_callback)
        self.platform_name = "Instagram"
        self.base_url = "https://www.instagram.com/"
        self.feed_url = "https://www.instagram.com/reels/"
        self.feed_keyword = "reels"