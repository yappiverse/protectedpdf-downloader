import asyncio
import os
from playwright.async_api import async_playwright, Page
from .utils import parse_cookie_string

class PDFDownloader:
    def __init__(self, url: str, cookie_string: str, output_path: str):
        self.url = url
        self.cookie_string = cookie_string
        self.output_path = output_path

    async def _scroll_page(self, page: Page):
        viewport_height = page.viewport_size['height']
        
        while True:
            start_height = await page.evaluate("document.body.scrollHeight")
            current_scroll = await page.evaluate("window.scrollY")
            
            is_at_bottom = (current_scroll + viewport_height) >= (start_height - 10)
            
            if not is_at_bottom:
                await page.mouse.wheel(0, viewport_height)
                await page.wait_for_timeout(500)
            else:
                await page.wait_for_timeout(3000)
                
                new_height = await page.evaluate("document.body.scrollHeight")
                
                if new_height <= start_height:
                    print("No new content loaded. Scrolling complete.")
                    break
                else:
                    print(f"Content loaded. specific height increased from {start_height} to {new_height}")

    async def _expand_page_for_printing(self, page: Page):
        await page.evaluate("""() => {
            document.body.style.height = 'auto';
            document.body.style.overflow = 'visible';
            document.documentElement.style.height = 'auto';
            document.documentElement.style.overflow = 'visible';
            
            const allElements = document.querySelectorAll('div, main, section, article');
            for (const el of allElements) {
                const style = window.getComputedStyle(el);
                if (style.height !== 'auto' && (style.overflowY === 'scroll' || style.overflowY === 'auto')) {
                    el.style.height = 'auto';
                    el.style.overflow = 'visible';
                }
            }
        }""")

    async def download(self):
        """Executes the download process."""
        async with async_playwright() as p:
            print("Launching browser...")
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()

            # Set cookies
            cookies = parse_cookie_string(self.cookie_string, self.url)
            await context.add_cookies(cookies)

            page = await context.new_page()
            
            print(f"Navigating to {self.url}...")
            await page.goto(self.url, wait_until="networkidle")

            await page.emulate_media(media="screen")

            await self._scroll_page(page)
            
            await self._expand_page_for_printing(page)

            await page.wait_for_timeout(3000) 

            output_dir = os.path.dirname(self.output_path)
            if output_dir and not os.path.exists(output_dir):
                print(f"Directory {output_dir} does not exist, creating it...")
                os.makedirs(output_dir, exist_ok=True)

            print(f"Saving PDF to {self.output_path}...")
            await page.pdf(path=self.output_path, format="A4", print_background=True)
            
            print("Done.")
            await browser.close()
