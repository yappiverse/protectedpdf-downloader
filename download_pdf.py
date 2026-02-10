import asyncio
from playwright.async_api import async_playwright
from tqdm.asyncio import tqdm
from src.downloader import PDFDownloader
from src.utils import generate_filename
from src.config import load_config
from src.logger import Logger

async def main():
    config = load_config()
    if not config:
        return

    print(f"Found {len(config.urls)} URLs to process. Concurrency: {config.concurrency}")
    
    logger = Logger()
    
    async with async_playwright() as p:
        print("Launching browser...")
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        
        sem = asyncio.Semaphore(config.concurrency)

        async def download_with_semaphore(index: int, url: str):
            async with sem:
                try:
                    custom_name = config.output_name if len(config.urls) == 1 else None
                    output_path = generate_filename(url, custom_name)
                    
                    downloader = PDFDownloader(url, config.cookies, output_path, context=context)
                    await downloader.download()
                    
                except Exception as e:
                    tqdm.write(f"Error downloading {url}: {e}")
                    logger.log_failure(url, e)

        tasks = [download_with_semaphore(i, url) for i, url in enumerate(config.urls)]
        
        print("Starting downloads...")
        await tqdm.gather(*tasks, desc="Downloading PDFs", unit="file")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
