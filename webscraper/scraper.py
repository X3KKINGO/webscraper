import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time
import re
from typing import List, Dict, Optional, Union
from concurrent.futures import ThreadPoolExecutor, as_completed

class WebScraper:
    def __init__(self, user_agent: str = "WebScraperBot/0.4", max_workers: int = 10):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent})
        self.delay = 0.5
        self.max_workers = max_workers

    def fetch_page(self, url: str) -> Optional[str]:
        """Merr HTML nga një URL."""
        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            time.sleep(self.delay)
            return response.text
        except Exception as e:
            print(f"❌ Gabim gjatë marrjes së {url}: {e}")
            return None

    def extract_all_urls(self, url: str, deep: bool = True) -> List[str]:
        """Gjen të gjitha URL-të (Deep Mode)."""
        html = self.fetch_page(url)
        if not html:
            return []

        soup = BeautifulSoup(html, 'html.parser')
        urls = set()

        # Linket standarde
        for a in soup.find_all('a', href=True):
            urls.add(urljoin(url, a['href']))

        # src, href, data-*
        for tag in soup.find_all(['link', 'script', 'img', 'iframe', 'form', 'video', 'audio']):
            for attr in ['href', 'src', 'action', 'data-src', 'data-href']:
                if tag.get(attr):
                    urls.add(urljoin(url, tag[attr]))

        # Meta tags
        for meta in soup.find_all('meta'):
            for attr in ['content', 'href']:
                val = meta.get(attr)
                if val and ('http' in str(val) or str(val).startswith('/')):
                    urls.add(urljoin(url, val))

        # Deep Regex (JS, JSON, etc.)
        if deep:
            url_pattern = re.compile(r'https?://[^\s\'"<>)]+')
            for match in url_pattern.findall(html):
                urls.add(match)

        # Filtrimi
        valid_urls = [u for u in urls if u.startswith(('http://', 'https://'))]
        return sorted(list(set(valid_urls)))

    def extract_text(self, url: str) -> str:
        html = self.fetch_page(url)
        if not html:
            return ""
        soup = BeautifulSoup(html, 'html.parser')
        for script in soup(["script", "style"]):
            script.decompose()
        return soup.get_text(separator="\n", strip=True)

    def extract_links(self, url: str) -> List[str]:
        return self.extract_all_urls(url, deep=False)

    def extract_images(self, url: str) -> List[Dict[str, str]]:
        html = self.fetch_page(url)
        if not html:
            return []
        soup = BeautifulSoup(html, 'html.parser')
        images = []
        for img in soup.find_all('img', src=True):
            images.append({
                "src": urljoin(url, img['src']),
                "alt": img.get('alt', '')
            })
        return images

    def extract_title(self, url: str) -> str:
        html = self.fetch_page(url)
        if not html:
            return ""
        soup = BeautifulSoup(html, 'html.parser')
        title = soup.find('title')
        return title.get_text(strip=True) if title else ""

    def scrape_multiple(self, urls: List[str], data_type: str = "text", deep: bool = False) -> Dict:
        """Multi-threading scraper."""
        results = {}
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_url = {}
            for u in urls:
                if data_type == "urls" or (data_type == "all" and deep):
                    future = executor.submit(self.extract_all_urls, u, deep=deep)
                elif data_type == "all":
                    future = executor.submit(self._scrape_all, u)
                else:
                    future = executor.submit(getattr(self, f"extract_{data_type}"), u)
                future_to_url[future] = u

            for future in as_completed(future_to_url):
                url = future_to_url[future]
                try:
                    results[url] = future.result()
                except Exception as e:
                    results[url] = f"ERROR: {e}"
        return results

    def _scrape_all(self, url: str) -> Dict:
        return {
            "title": self.extract_title(url),
            "text": self.extract_text(url)[:1500],
            "urls": self.extract_all_urls(url, deep=True)[:100],
            "images": self.extract_images(url)[:30]
        }