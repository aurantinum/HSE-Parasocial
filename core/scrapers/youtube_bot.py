from core.scrapers.base_scraper import BaseScraper

class YouTubeBot(BaseScraper):
    def __init__(self, persona, status_callback=None, data_callback=None, clear_callback=None):
        super().__init__(persona, status_callback, data_callback, clear_callback)
        self.platform_name = "YouTube Shorts"
        self.base_url = "https://www.youtube.com/"
        self.feed_url = "https://www.youtube.com/shorts/"
        self.feed_keyword = "shorts"