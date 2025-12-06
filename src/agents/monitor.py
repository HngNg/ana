import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List
from src.models.base import Paper, ProcessingStatus
from src.core.database import SessionLocal
from src.core.config import get_settings
import logging
from playwright.sync_api import sync_playwright
import re

logger = logging.getLogger(__name__)
settings = get_settings()

class MonitorAgent:
    def __init__(self):
        self.db = SessionLocal()

    def fetch_huggingface_daily(self, date_str: str = None, limit: int = None) -> List[Paper]:
        """
        Fetches top papers from HuggingFace Daily Papers.
        If date_str is provided (YYYY-MM-DD), fetches for that specific date.
        Otherwise, fetches for the current date.
        """
        if not date_str:
            date_str = datetime.now().strftime("%Y-%m-%d")
            
        # User suggested structure: https://huggingface.co/papers/date/current-date
        # Verified that this works.
        
        url = f"https://huggingface.co/papers/date/{date_str}"
        logger.info(f"Fetching HuggingFace papers from: {url}")
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, "html.parser")
            
            papers = []
            seen_urls = set()
            
            # Find all article tags which usually contain the paper info
            # Or iterate all links and be smarter about filtering
            
            for link in soup.find_all("a", href=True):
                href = link["href"]
                
                if href.startswith("/papers/") and "community" not in href:
                    # Construct full URL
                    full_url = f"https://huggingface.co{href}"
                    
                    # Skip if we've seen this URL in this run
                    if full_url in seen_urls:
                        continue
                        
                    title = link.get_text(strip=True)
                    
                    # Filter out noise (e.g. "11 authors", numbers)
                    if not title or len(title) < 10 or title[0].isdigit() or "authors" in title.lower():
                        continue

                    # Check DB for existing
                    existing = self.db.query(Paper).filter(Paper.url == full_url).first()
                    if not existing:
                        paper = Paper(
                            title=title,
                            url=full_url,
                            source="HuggingFace",
                            published_date=datetime.utcnow(),
                            status=ProcessingStatus.PENDING.value
                        )
                        papers.append(paper)
                        seen_urls.add(full_url)
                        
                        if limit and len(papers) >= limit:
                            break
            
            return papers
        except Exception as e:
            logger.error(f"Error fetching HuggingFace papers: {e}")
            return []

    def save_papers(self, papers: List[Paper]):
        if not papers:
            return
        
        try:
            self.db.add_all(papers)
            self.db.commit()
            logger.info(f"Saved {len(papers)} new papers.")
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error saving papers: {e}")

    def scrape_facebook(self, page_url: str = "https://www.facebook.com/cung.AI.VN", headless: bool = True, screenshot_path: str = None) -> List[Paper]:
        """
        Scrapes Facebook page for papers using Playwright.
        """

        
        logger.info(f"Scraping Facebook page: {page_url}")
        papers = []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=headless)
                page = browser.new_page()
                
                # Go to page
                page.goto(page_url, timeout=60000)
                page.wait_for_load_state("networkidle")
                
                if screenshot_path:
                    page.screenshot(path=screenshot_path)
                    logger.info(f"Screenshot saved to {screenshot_path}")
                
                # 1. Try to close the login popup
                try:
                    # Common selector for the "X" button on the login popup
                    # It often has aria-label="Close"
                    close_button = page.locator("div[aria-label='Close']").first
                    if close_button.is_visible():
                        logger.info("Closing login popup...")
                        close_button.click()
                        page.wait_for_timeout(1000)
                except Exception as e:
                    logger.warning(f"Could not close login popup: {e}")

                # 2. Expand "See more" buttons
                # We only expect 1-2 posts, so let's try to expand them
                try:
                    # Look for "See more" text
                    see_more_buttons = page.locator("text=See more").all()
                    logger.info(f"Found {len(see_more_buttons)} 'See more' buttons.")
                    for btn in see_more_buttons:
                        if btn.is_visible():
                            try:
                                btn.click(timeout=1000)
                                page.wait_for_timeout(500)
                            except:
                                pass
                except Exception as e:
                    logger.warning(f"Error expanding posts: {e}")
                
                # Capture screenshot after interaction
                if screenshot_path:
                    page.screenshot(path=screenshot_path)
                    logger.info(f"Screenshot saved to {screenshot_path}")
                
                # Extract content
                # Facebook structure is complex and obfuscated. 
                # We'll look for links that look like arXiv or HF papers in the text content of posts.
                
                content = page.content()
                soup = BeautifulSoup(content, "html.parser")
                
                # Find all links in the page content
                # This is a heuristic approach. A more robust one would identify post containers.
                
                seen_urls = set()
                
                # Regex for ArXiv and HF
                arxiv_pattern = re.compile(r'arxiv\.org/abs/(\d+\.\d+)')
                hf_pattern = re.compile(r'huggingface\.co/papers/(\d+\.\d+)')
                
                # Iterate over all text or links
                # Better: find all 'a' tags and check href, AND check text content for URLs
                
                for link in soup.find_all("a", href=True):
                    href = link["href"]
                    full_url = href
                    
                    # Handle Facebook redirects first
                    if "l.facebook.com/l.php" in href:
                        try:
                            from urllib.parse import parse_qs, urlparse, unquote
                            parsed = urlparse(href)
                            real_url = parse_qs(parsed.query).get('u', [None])[0]
                            if real_url:
                                full_url = unquote(real_url)
                        except:
                            pass
                    
                    # Check for target domains
                    if "arxiv.org/abs/" in full_url or "huggingface.co/papers/" in full_url:
                        if full_url in seen_urls:
                            continue
                            
                        title = link.get_text(strip=True) or "Unknown Title"
                        
                        existing = self.db.query(Paper).filter(Paper.url == full_url).first()
                        if not existing:
                            paper = Paper(
                                title=title,
                                url=full_url,
                                source="Facebook",
                                published_date=datetime.utcnow(),
                                status=ProcessingStatus.PENDING.value
                            )
                            papers.append(paper)
                            seen_urls.add(full_url)
                
                browser.close()
                
        except Exception as e:
            logger.error(f"Error scraping Facebook: {e}")
            
        return papers

    def run(self, limit: int = None):
        logger.info("Starting Monitor Agent...")
        
        # HuggingFace
        hf_papers = self.fetch_huggingface_daily(limit=limit)
        self.save_papers(hf_papers)
        
        # Facebook
        # fb_papers = self.scrape_facebook() # Skip FB for now if limiting, or pass limit if implemented
        # self.save_papers(fb_papers)
