import argparse
import asyncio
from playwright.async_api import async_playwright
from src.downloader import PDFDownloader
from src.utils import generate_filename
from tqdm.asyncio import tqdm

async def main():
    parser = argparse.ArgumentParser(description="Download PDF from protected site.")
    parser.add_argument("url", nargs="?", help="The URL of the document viewer (optional if --file is used)")
    parser.add_argument("--file", "-f", help="Path to a file containing a list of URLs")
    parser.add_argument("--cookies", help="Cookie string from browser", required=True)
    parser.add_argument("--name", help="Custom output filename (optional, only for single URL)")
    parser.add_argument("--concurrency", "-c", type=int, default=1, help="Number of concurrent downloads (default: 1)")
    
    args = parser.parse_args()
    
    if not args.url and not args.file:
        parser.error("You must provide either a URL or a file with URLs.")
        
    urls = []
    if args.file:
        try:
            with open(args.file, "r") as f:
                urls = [line.strip() for line in f if line.strip()]
        except FileNotFoundError:
            print(f"Error: File '{args.file}' not found.")
            return
    elif args.url:
        urls.append(args.url)
        
    print(f"Found {len(urls)} URLs to process. Concurrency: {args.concurrency}")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        
        sem = asyncio.Semaphore(args.concurrency)

        async def download_with_semaphore(index: int, url: str):
            async with sem:
                try:
                    custom_name = args.name if len(urls) == 1 else None
                    output_path = generate_filename(url, custom_name)
                    
                    downloader = PDFDownloader(url, args.cookies, output_path, context=context)
                    await downloader.download()
                    
                except Exception as e:
                    tqdm.write(f"Error downloading {url}: {e}")
                    with open("failed_urls.txt", "a") as f:
                        f.write(f"{url}\n")

        tasks = [download_with_semaphore(i, url) for i, url in enumerate(urls)]
        
        await tqdm.gather(*tasks, desc="Downloading PDFs", unit="file")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
