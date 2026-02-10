import argparse
import asyncio
from src.downloader import PDFDownloader
from src.utils import generate_filename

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
    
    sem = asyncio.Semaphore(args.concurrency)

    async def download_with_semaphore(index: int, url: str):
        async with sem:
            print(f"\n[{index+1}/{len(urls)}] Starting: {url}")
            
            # Determine filename
            # Only use custom name if processing a single URL
            custom_name = args.name if len(urls) == 1 else None
            output_path = generate_filename(url, custom_name)
            
            downloader = PDFDownloader(url, args.cookies, output_path)
            await downloader.download()
            
            print(f"[{index+1}/{len(urls)}] Finished: {output_path}")

    tasks = [download_with_semaphore(i, url) for i, url in enumerate(urls)]
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())
