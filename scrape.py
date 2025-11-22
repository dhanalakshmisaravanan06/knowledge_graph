import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class AmazonBookScraper:
    def __init__(self):
        self.base_url = "https://www.amazon.in/s?k=books&crid=PL1EWQ889IA1&sprefix=books%2Caps%2C323&ref=nb_sb_noss_2"
        self.book_urls = []
        self.book_details = []
        self.books_file = "book_urls.json"
        self.details_file = "book_details.json"
        
    async def scrape_book_urls(self, browser, num_pages=20):
        """Scrape book URLs from Amazon search results for multiple pages"""
        logger.info(f"Starting to scrape book URLs from {num_pages} pages")
        
        page = await browser.new_page()
        try:
            # Set user agent to avoid blocks
            await page.set_extra_http_headers({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            
            current_page = 1
            while current_page <= num_pages:
                try:
                    if current_page == 1:
                        logger.info(f"Navigating to page {current_page}: {self.base_url}")
                        await page.goto(self.base_url, wait_until="domcontentloaded", timeout=30000)
                    else:
                        # Click next button
                        next_button = page.locator(
                            'a[class*="s-pagination-next"]'
                        )
                        
                        if not await next_button.is_visible():
                            logger.warning(f"Next button not found on page {current_page}. Stopping pagination.")
                            break
                        
                        logger.info(f"Clicking next button to go to page {current_page}")
                        await next_button.click()
                        await page.wait_for_timeout(2000)  # Wait for page load
                    
                    # Wait for book links to load
                    await page.wait_for_selector(
                        'a.a-link-normal.s-line-clamp-2.s-line-clamp-3-for-col-12',
                        timeout=15000
                    )
                    
                    # Extract all book URLs from current page
                    book_links = await page.locator(
                        'a.a-link-normal.s-line-clamp-2.s-line-clamp-3-for-col-12'
                    ).all()
                    
                    page_book_urls = []
                    for link in book_links:
                        try:
                            href = await link.get_attribute('href')
                            if href:
                                full_url = f"https://www.amazon.in{href}"
                                page_book_urls.append(full_url)
                                self.book_urls.append(full_url)
                        except Exception as e:
                            logger.error(f"Error extracting book URL: {e}")
                            continue
                    
                    logger.info(f"Page {current_page}: Found {len(page_book_urls)} books. Total so far: {len(self.book_urls)}")
                    
                    # Save URLs immediately after getting them
                    self.save_book_urls()
                    
                    current_page += 1
                    await page.wait_for_timeout(1000)  # Respectful delay between page loads
                    
                except PlaywrightTimeoutError:
                    logger.error(f"Timeout while processing page {current_page}")
                    current_page += 1
                    continue
                except Exception as e:
                    logger.error(f"Error processing page {current_page}: {e}")
                    current_page += 1
                    continue
            
            logger.info(f"Finished scraping URLs. Total books found: {len(self.book_urls)}")
            
        finally:
            await page.close()
    
    def save_book_urls(self):
        """Save book URLs to JSON file"""
        try:
            with open(self.books_file, 'w', encoding='utf-8') as f:
                json.dump({
                    "timestamp": datetime.now().isoformat(),
                    "total_urls": len(self.book_urls),
                    "urls": self.book_urls
                }, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved {len(self.book_urls)} book URLs to {self.books_file}")
        except Exception as e:
            logger.error(f"Error saving book URLs: {e}")
    
    async def scrape_book_details(self, browser):
        """Scrape details from each book URL"""
        logger.info(f"Starting to scrape details from {len(self.book_urls)} books")
        
        page = await browser.new_page()
        
        try:
            await page.set_extra_http_headers({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            
            for index, url in enumerate(self.book_urls, 1):
                try:
                    logger.info(f"[{index}/{len(self.book_urls)}] Scraping: {url}")
                    await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                    
                    # Wait for title element
                    await page.wait_for_selector('h1#title', timeout=10000)
                    
                    book_info = {
                        "url": url,
                        "title": None,
                        "subtitle": None,
                        "author": None,
                        "description": None,
                        "price": None,
                        "scraped_at": datetime.now().isoformat()
                    }
                    
                    # Extract Title
                    try:
                        title_span = page.locator('span#productTitle')
                        if await title_span.is_visible():
                            book_info["title"] = (await title_span.inner_text()).strip()
                            logger.info(f"  Title: {book_info['title']}")
                    except Exception as e:
                        logger.warning(f"  Could not extract title: {e}")
                    
                    # Extract Subtitle
                    try:
                        subtitle_span = page.locator('span#productSubtitle')
                        if await subtitle_span.is_visible():
                            book_info["subtitle"] = (await subtitle_span.inner_text()).strip()
                            logger.info(f"  Subtitle: {book_info['subtitle']}")
                    except Exception as e:
                        logger.warning(f"  Could not extract subtitle: {e}")
                    
                    # Extract Author
                    try:
                        author_link = page.locator('span.author.notFaded a.a-link-normal').first
                        if await author_link.is_visible():
                            book_info["author"] = (await author_link.inner_text()).strip()
                            logger.info(f"  Author: {book_info['author']}")
                    except Exception as e:
                        logger.warning(f"  Could not extract author: {e}")
                    
                    # Extract Description
                    try:
                        # Try multiple possible description selectors
                        description = None
                        
                        # Try first possible selector
                        desc_elem = page.locator('div#feature-bullets')
                        if await desc_elem.is_visible():
                            description = (await desc_elem.inner_text()).strip()
                        else:
                            # Try alternative selector
                            desc_elem = page.locator('div.feature-bullets-btf')
                            if await desc_elem.is_visible():
                                description = (await desc_elem.inner_text()).strip()
                            else:
                                # Try to get from any span containing description
                                all_text = await page.content()
                                if description is None:
                                    description = "Description not found"
                        
                        book_info["description"] = description
                        if description and description != "Description not found":
                            logger.info(f"  Description: {description[:100]}...")
                    except Exception as e:
                        logger.warning(f"  Could not extract description: {e}")
                    
                    # Extract Price
                    try:
                        price_span = page.locator('span.aok-offscreen').first
                        if await price_span.is_visible():
                            price_text = await price_span.inner_text()
                            if "with" in price_text or "₹" in price_text:
                                book_info["price"] = price_text.strip()
                                logger.info(f"  Price: {book_info['price']}")
                    except Exception as e:
                        logger.warning(f"  Could not extract price: {e}")
                    
                    # Note: reading_age extraction removed per request
                    
                    # Add to details list
                    self.book_details.append(book_info)
                    
                    # Save immediately after each book
                    self.save_book_details()
                    
                    # Respectful delay between requests
                    await page.wait_for_timeout(1000)
                    
                except PlaywrightTimeoutError:
                    logger.error(f"Timeout while scraping {url}")
                    continue
                except Exception as e:
                    logger.error(f"Error scraping {url}: {e}")
                    continue
            
            logger.info(f"Finished scraping details. Total books processed: {len(self.book_details)}")
            
        finally:
            await page.close()
    
    def save_book_details(self):
        """Save book details to JSON file"""
        try:
            with open(self.details_file, 'w', encoding='utf-8') as f:
                json.dump({
                    "timestamp": datetime.now().isoformat(),
                    "total_books": len(self.book_details),
                    "books": self.book_details
                }, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved details for {len(self.book_details)} books to {self.details_file}")
        except Exception as e:
            logger.error(f"Error saving book details: {e}")
    
    async def run(self, num_pages=20):
        """Main execution flow"""
        logger.info("=" * 80)
        logger.info("Starting Amazon Book Scraper")
        logger.info("=" * 80)
        
        async with async_playwright() as p:
            # Launch browser
            browser = await p.chromium.launch(headless=True)
            logger.info("Browser launched successfully")
            
            try:
                # Step 1 & 2: Scrape book URLs from multiple pages
                await self.scrape_book_urls(browser, num_pages)
                
                # Step 3-6: Scrape details from each book
                await self.scrape_book_details(browser)
                
                logger.info("=" * 80)
                logger.info("Scraping completed successfully!")
                logger.info(f"Total URLs scraped: {len(self.book_urls)}")
                logger.info(f"Total details collected: {len(self.book_details)}")
                logger.info(f"URLs saved to: {self.books_file}")
                logger.info(f"Details saved to: {self.details_file}")
                logger.info("=" * 80)
                
            except Exception as e:
                logger.error(f"Error during scraping: {e}")
            finally:
                await browser.close()
                logger.info("Browser closed")


async def main():
    """Entry point"""
    scraper = AmazonBookScraper()
    await scraper.run(num_pages=20)


if __name__ == "__main__":
    asyncio.run(main())
