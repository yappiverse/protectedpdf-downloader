import argparse
import json
import os
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class Config:
    urls: List[str]
    cookies: str
    concurrency: int
    output_name: Optional[str] = None

def load_config() -> Optional[Config]:
    """Parses arguments and loads configuration from JSON."""
    parser = argparse.ArgumentParser(description="Download PDF from protected site.")
    parser.add_argument("url", nargs="?", help="The URL of the document viewer (optional, for single file mode)")
    parser.add_argument("--config", default="config.json", help="Path to JSON config file (default: config.json)")
    parser.add_argument("--cookies", help="Cookie string (overrides config.json for single URL mode)")
    parser.add_argument("--output", help="Custom output filename (single URL mode only)")
    parser.add_argument("--concurrency", "-c", type=int, help="Override concurrency from config")
    
    args = parser.parse_args()

    # Load JSON Config
    json_config = {}
    if os.path.exists(args.config):
        try:
            with open(args.config, "r") as f:
                json_config = json.load(f)
        except json.JSONDecodeError:
            print(f"Error: Failed to parse {args.config}")
            return None
    
    # Merge/Determine Values
    urls = []
    cookies = args.cookies or json_config.get("cookies", "")
    concurrency = args.concurrency or json_config.get("concurrency", 1)

    if args.url:
        urls.append(args.url)
        if not cookies:
             # Basic validation for CLI usage
             print("Error: Cookies must be provided via --cookies or config.json")
             return None
    elif json_config.get("urls"):
        urls = json_config["urls"]
        if not cookies:
             print("Error: 'cookies' missing in config.json")
             return None
    else:
        print("No URLs found. Provide a URL argument or set 'urls' in config.json")
        return None

    return Config(
        urls=urls,
        cookies=cookies,
        concurrency=concurrency,
        output_name=args.output
    )
