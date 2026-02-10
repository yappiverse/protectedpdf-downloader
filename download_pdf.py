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
        
    print(f"Found {len(urls)} URLs to process.")
    
    for i, url in enumerate(urls):
        print(f"\n[{i+1}/{len(urls)}] Processing: {url}")
        
        # Determine filename
        # Only use custom name if processing a single URL
        custom_name = args.name if len(urls) == 1 else None
        output_path = generate_filename(url, custom_name)
        
        downloader = PDFDownloader(url, args.cookies, output_path)
        await downloader.download()
        
        if i < len(urls) - 1:
            print("Waiting 2 seconds before next download...")
            await asyncio.sleep(2)

if __name__ == "__main__":
    asyncio.run(main())
