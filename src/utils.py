from urllib.parse import urlparse
import os
from typing import List, Dict, Optional

def parse_cookie_string(cookie_string: str, url: str) -> List[Dict]:
    cookies = []
    if not cookie_string:
        return cookies

    for cookie in cookie_string.split(';'):
        if '=' in cookie:
            name, value = cookie.strip().split('=', 1)
            cookies.append({'name': name, 'value': value, 'url': url})
    return cookies

def generate_filename(url: str, custom_name: Optional[str], output_dir: str = "download") -> str:
    ensure_directory_exists(output_dir)
    
    if custom_name:
        filename = custom_name
        if not filename.endswith('.pdf'):
            filename += '.pdf'
    else:
        path = urlparse(url).path
        clean_path = path.strip('/').replace('/', '-')
        if not clean_path:
            clean_path = "document"
        filename = f"{clean_path}.pdf"
    
    return os.path.join(output_dir, filename)

def ensure_directory_exists(path: str):
    if path and not os.path.exists(path):
        os.makedirs(path)
