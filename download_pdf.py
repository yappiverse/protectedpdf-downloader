import argparse
import asyncio
from playwright.async_api import async_playwright
from src.downloader import PDFDownloader
from src.utils import generate_filename
from tqdm.asyncio import tqdm
import json
from datetime import datetime
import os
async def main():
    parser = argparse.ArgumentParser(description="Download PDF from protected site.")
    parser.add_argument("url", nargs="?", help="The URL of the document viewer (optional, for single file mode)")
    parser.add_argument("--config", default="config.json", help="Path to JSON config file (default: config.json)")
    parser.add_argument("--cookies", help="Cookie string (overrides config.json for single URL mode)")
    parser.add_argument("--output", help="Custom output filename (single URL mode only)")
    parser.add_argument("--concurrency", "-c", type=int, help="Override concurrency from config")
    
    args = parser.parse_args()

    config = {}
    if os.path.exists(args.config):
        try:
            with open(args.config, "r") as f:
                config = json.load(f)
        except json.JSONDecodeError:
            print(f"Error: Failed to parse {args.config}")
            return
    
    urls = []
    cookies = args.cookies or config.get("cookies", "")
    concurrency = args.concurrency or config.get("concurrency", 1)

    if args.url:
        urls.append(args.url)
        if not cookies:
             parser.error("Cookies must be provided via --cookies or config.json")
    elif config.get("urls"):
        urls = config["urls"]
        if not cookies:
             print("Error: 'cookies' missing in config.json")
             return
    else:
        print("No URLs found. Provide a URL argument or set 'urls' in config.json")
        return

    print(f"Found {len(urls)} URLs to process. Concurrency: {concurrency}")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        
        sem = asyncio.Semaphore(concurrency)

        async def download_with_semaphore(index: int, url: str):
            async with sem:
                try:
                    custom_name = args.output if len(urls) == 1 else None
                    output_path = generate_filename(url, custom_name)
                    
                    downloader = PDFDownloader(url, cookies, output_path, context=context)
                    await downloader.download()
                    
                except Exception as e:
                    tqdm.write(f"Error downloading {url}: {e}")
                    
                    error_entry = {
                        "url": url,
                        "error": str(e),
                        "timestamp": datetime.now().isoformat()
                    }
                    
                    failed_log = []
                    if os.path.exists("failed.json"):
                        try:
                            with open("failed.json", "r") as f:
                                failed_log = json.load(f)
                        except:
                            pass
                    
                    failed_log.append(error_entry)
                    
                    with open("failed.json", "w") as f:
                        json.dump(failed_log, f, indent=2)

        tasks = [download_with_semaphore(i, url) for i, url in enumerate(urls)]
        
        await tqdm.gather(*tasks, desc="Downloading PDFs", unit="file")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
