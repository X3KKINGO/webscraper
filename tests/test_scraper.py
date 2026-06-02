import unittest
from webscraper.scraper import WebScraper

class TestWebScraper(unittest.TestCase):
    def setUp(self):
        self.scraper = WebScraper()

    def test_extract_title(self):
        title = self.scraper.extract_title("https://httpbin.org/html")
        self.assertIsInstance(title, str)

    def test_deep_urls(self):
        urls = self.scraper.extract_all_urls("https://httpbin.org/html", deep=True)
        self.assertIsInstance(urls, list)

if __name__ == '__main__':
    unittest.main()