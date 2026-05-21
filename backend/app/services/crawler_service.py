"""Deep web crawler for AOT website."""
import asyncio
import os
import re
import json
from datetime import datetime
from typing import List, Dict, Any, Optional, Set
from urllib.parse import urljoin, urlparse
import aiohttp
from bs4 import BeautifulSoup
from app.config import get_settings
from app.models.schemas import CrawlResult, SourceType
import logging

logger = logging.getLogger(__name__)


class AOTCrawler:
    def __init__(self):
        self.settings = get_settings()
        self.visited_urls: Set[str] = set()
        self.crawled_pages: List[CrawlResult] = []
        self.pdf_links: List[str] = []
        self.docx_links: List[str] = []
        self.error_log: List[str] = []
        self.is_running = False
        self.started_at: Optional[datetime] = None
        self.completed_at: Optional[datetime] = None

    def normalize_url(self, url: str) -> str:
        return url.split('#')[0].rstrip('/')

    def is_valid_url(self, url: str) -> bool:
        base_domain = urlparse(self.settings.aot_base_url).netloc
        url_domain = urlparse(url).netloc
        return (
            url_domain == base_domain or 'aot.edu.in' in url_domain
        ) and not any(blocked in url for blocked in [
            '/cdn-cgi/', '/wp-admin/', '/wp-login.php', '/xmlrpc.php',
            '?s=', '/feed/', '/comments/',
            # Elementor/ElementsKit template + megamenu artifacts — pure chrome.
            'elementskit_template=',
            '/elementskit-content/dynamic-content-',
            '/_elementskit/',
        ])

    def extract_links(self, soup: BeautifulSoup, current_url: str) -> List[str]:
        links = []
        for a_tag in soup.find_all('a', href=True):
            full_url = self.normalize_url(urljoin(current_url, a_tag['href']))
            if self.is_valid_url(full_url) and full_url not in self.visited_urls:
                links.append(full_url)
        return list(set(links))

    # ---- Elementor-aware content extraction --------------------------------
    # AOT pages have no <main>/<article>; they're built with Elementor. The
    # real content lives in .elementor-widget-container blocks; the repeated
    # site chrome lives in .elementor-location-header / .elementor-location-footer
    # and .ekit-template-content-header/footer.

    _CHROME_SELECTORS = (
        'script', 'style', 'nav', 'footer', 'aside', 'header',
        'form', 'iframe', 'noscript',
    )
    _CHROME_CLASS_FRAGMENTS = (
        'elementor-location-header', 'elementor-location-footer',
        'ekit-template-content-header', 'ekit-template-content-footer',
        'site-header', 'site-footer',
    )

    def extract_content(self, soup: BeautifulSoup) -> str:
        # Strip global chrome by tag and by class fragment.
        for element in soup(self._CHROME_SELECTORS):
            element.decompose()
        for frag in self._CHROME_CLASS_FRAGMENTS:
            for el in soup.select(f'[class*="{frag}"]'):
                el.decompose()

        text = self._extract_text_from_containers(soup)
        if not text:
            return ""
        text = self._strip_global_chrome(text)
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r' {2,}', ' ', text)
        return text.strip()

    def _extract_text_from_containers(self, soup: BeautifulSoup) -> str:
        # Try semantic containers first.
        for tag in ('main', 'article'):
            el = soup.find(tag)
            if el:
                return el.get_text(separator='\n', strip=True)
        for cls in ('entry-content', 'page-content', 'content', 'main-content'):
            el = soup.find('div', class_=cls)
            if el:
                return el.get_text(separator='\n', strip=True)
        # Elementor fallback: concatenate all widget containers.
        widgets = soup.select('.elementor-widget-container')
        if widgets:
            parts = [w.get_text(separator='\n', strip=True) for w in widgets]
            parts = [p for p in parts if p]
            if parts:
                return '\n\n'.join(parts)
        # Last resort.
        return soup.body.get_text(separator='\n', strip=True) if soup.body else ""

    # Markers identified across the 113 captured AOT pages; reliable enough
    # to strip without over-cutting.
    _FOOTER_MARKERS = (
        # Pre-footer global "Download" widget (present on 84/104 pages — strip
        # before it pollutes chunks with placement-brochure / academic-calendar
        # link text that the model otherwise parrots back as a "see the link"
        # answer). Anchored on the "Download Placement Brochure" / "Download
        # Academic Calendar" pair so we never cut a legitimate "Download"
        # heading on pages like e-resources.
        r'\nDownload\s*\nDownload Placement Brochure',
        r'\nDownload\s*\nDownload Academic Calendar',
        # Variant where the widget starts with a literal "Download Brochure"
        # link rather than a bare "Download" heading (board-of-governors,
        # international-conference). Both pages use it only as a widget link.
        r'\nDownload Brochure\b',
        r'\nAccreditation\s*&\s*Alliances\s*:-',
        r'\nTotal Visitors:',
        r'\n©\s*Copyright',
        r'\nQuick\s*links\b',
        r'\nVisit Our Old Website',
    )

    def _strip_global_chrome(self, text: str) -> str:
        # --- Header: cut everything up to and including the "Home /" breadcrumb.
        m = re.search(r'\bHome\s*/\s*\n', text)
        if m:
            text = text[m.end():]
        else:
            # Fallback: skip past the second occurrence of the contact email
            # (the header repeats it twice in the global pattern).
            idx = -1
            for _ in range(2):
                nxt = text.find('[email protected]', idx + 1)
                if nxt == -1:
                    break
                idx = nxt
            if idx != -1:
                nl = text.find('\n', idx)
                if nl != -1:
                    text = text[nl + 1:]

        # --- Footer: cut at the earliest footer signature we find.
        cut = len(text)
        for pat in self._FOOTER_MARKERS:
            fm = re.search(pat, text)
            if fm:
                cut = min(cut, fm.start())
        return text[:cut].rstrip()

    def extract_pdfs_and_docs(self, soup: BeautifulSoup, current_url: str) -> Dict[str, List[str]]:
        pdfs, docxs = [], []
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href'].lower()
            if href.endswith('.pdf'):
                full_url = urljoin(current_url, a_tag['href'])
                if full_url not in self.pdf_links:
                    pdfs.append(full_url)
                    self.pdf_links.append(full_url)
            elif href.endswith('.docx') or href.endswith('.doc'):
                full_url = urljoin(current_url, a_tag['href'])
                if full_url not in self.docx_links:
                    docxs.append(full_url)
                    self.docx_links.append(full_url)
        return {"pdfs": pdfs, "docxs": docxs}

    async def fetch_page(self, url: str) -> Optional[str]:
        try:
            async with aiohttp.ClientSession() as session:
                headers = {'User-Agent': 'AOT-Intelligence-Crawler/1.0 (Educational Purpose)'}
                async with session.get(url, headers=headers,
                                       timeout=aiohttp.ClientTimeout(total=30),
                                       ssl=False) as response:
                    if response.status == 200:
                        return await response.text()
                    self.error_log.append(f"HTTP {response.status} for {url}")
                    return None
        except asyncio.TimeoutError:
            self.error_log.append(f"Timeout fetching {url}")
            return None
        except Exception as e:
            self.error_log.append(f"Error fetching {url}: {str(e)}")
            return None

    async def fetch_sitemap_urls(self) -> List[str]:
        sitemap_urls = []
        try:
            sitemap_content = await self.fetch_page(self.settings.aot_sitemap_url)
            if sitemap_content:
                soup = BeautifulSoup(sitemap_content, 'xml')
                for loc in soup.find_all('loc'):
                    sub_url = loc.text
                    if sub_url.endswith('.xml'):
                        sub_content = await self.fetch_page(sub_url)
                        if sub_content:
                            sub_soup = BeautifulSoup(sub_content, 'xml')
                            for url_loc in sub_soup.find_all('url'):
                                url_tag = url_loc.find('loc')
                                if url_tag:
                                    url = self.normalize_url(url_tag.text)
                                    if self.is_valid_url(url):
                                        sitemap_urls.append(url)
                        await asyncio.sleep(0.1)
        except Exception as e:
            logger.error(f"Error fetching sitemap: {e}")
        return list(set(sitemap_urls))

    async def crawl_page(self, url: str, depth: int = 0) -> Optional[CrawlResult]:
        if depth > self.settings.crawl_max_depth:
            return None
        url = self.normalize_url(url)
        if url in self.visited_urls:
            return None
        self.visited_urls.add(url)

        html_content = await self.fetch_page(url)
        if not html_content:
            return None

        soup = BeautifulSoup(html_content, 'lxml')
        title_tag = soup.find('title')
        title = title_tag.text.strip() if title_tag else urlparse(url).path
        content = self.extract_content(soup)
        links = self.extract_links(soup, url)
        self.extract_pdfs_and_docs(soup, url)

        result = CrawlResult(url=url, title=title, content=content,
                             source_type=SourceType.PAGE, links_found=len(links), depth=depth)
        await self._save_crawled_content(result)
        return result

    async def _save_crawled_content(self, result: CrawlResult) -> None:
        safe_filename = re.sub(r'[^\w\-_.]', '_', result.url)[-100:]
        filepath = os.path.join(self.settings.crawled_pages_dir, f"{safe_filename}.json")
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump({
                "url": result.url, "title": result.title, "content": result.content,
                "source_type": result.source_type.value, "links_found": result.links_found,
                "depth": result.depth, "timestamp": result.timestamp.isoformat()
            }, f, ensure_ascii=False, indent=2)

    async def download_document(self, url: str, doc_type: str) -> Optional[str]:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=60)) as response:
                    if response.status == 200:
                        filename = os.path.basename(urlparse(url).path) or f"doc_{len(self.pdf_links)}"
                        filepath = os.path.join(self.settings.documents_dir, filename)
                        content = await response.read()
                        with open(filepath, 'wb') as f:
                            f.write(content)
                        return filepath
        except Exception as e:
            self.error_log.append(f"Error downloading {url}: {str(e)}")
            return None

    async def crawl_website(self, max_pages: Optional[int] = None) -> Dict[str, Any]:
        if self.is_running:
            return {"error": "Crawler already running"}

        self.is_running = True
        self.started_at = datetime.now()
        self.crawled_pages = []
        self.visited_urls = set()
        self.error_log = []
        max_pages = max_pages or self.settings.crawl_max_pages

        try:
            logger.info("Fetching sitemap URLs...")
            sitemap_urls = await self.fetch_sitemap_urls()
            sitemap_urls = [u for u in sitemap_urls if self.is_valid_url(u)]
            logger.info(f"Found {len(sitemap_urls)} crawlable URLs from sitemap")

            for i, url in enumerate(sitemap_urls[:max_pages]):
                if len(self.crawled_pages) >= max_pages:
                    break
                logger.info(f"Crawling {i+1}/{len(sitemap_urls[:max_pages])}: {url}")
                result = await self.crawl_page(url)
                if result:
                    self.crawled_pages.append(result)
                await asyncio.sleep(self.settings.crawl_delay_seconds)

            logger.info(f"Downloading {len(self.pdf_links)} PDFs...")
            for pdf_url in self.pdf_links[:50]:
                await self.download_document(pdf_url, "pdf")
                await asyncio.sleep(1)

        except Exception as e:
            logger.error(f"Crawling error: {e}")
            self.error_log.append(str(e))
        finally:
            self.is_running = False
            self.completed_at = datetime.now()

        return {
            "pages_crawled": len(self.crawled_pages),
            "documents_found": len(self.pdf_links) + len(self.docx_links),
            "errors": self.error_log,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }

    def get_status(self) -> Dict[str, Any]:
        return {
            "is_running": self.is_running,
            "pages_crawled": len(self.crawled_pages),
            "documents_found": len(self.pdf_links) + len(self.docx_links),
            "errors": self.error_log,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }


_crawler: Optional[AOTCrawler] = None


def get_crawler() -> AOTCrawler:
    global _crawler
    if _crawler is None:
        _crawler = AOTCrawler()
    return _crawler
