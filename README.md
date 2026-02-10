# Protected PDF Downloader

A Python utity to download PDF documents from `berkarirojk.id` that are protected behind a login. This tool uses Playwright to simulate a browser session, access the document viewer, and save the content as a high-quality PDF.

This tool might work for other sites that use the same document viewer, but it is not guaranteed to work for all sites.

## Features

- **Bypass Login**: Uses your session cookies to authenticate and access protected documents.
- **Smart Scrolling**: Automatically scrolls through the document viewer to trigger lazy-loading of all pages.
- **Print Optimization**: Dynamically adjusts the page layout (CSS) before printing to ensure no content is cut off and the PDF is formatted correctly.
- **Batch Processing**: Supports downloading multiple documents sequentially from a list of URLs in a text file.
- **Custom Naming**: Allows you to specify a custom filename for the output PDF.

## Prerequisites

- **Python 3.8** or higher.
- A web browser (Chrome, Edge, Firefox) to retrieve your session cookies.

## Installation

1.  **Clone the repository** (or download the files):

    ```bash
    git clone <repository_url>
    cd <repository_directory>
    ```

2.  **Create a virtual environment** (recommended to avoid conflicts):

    ```bash
    python3 -m venv .venv
    source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
    ```

3.  **Install dependencies**:

    ```bash
    pip install -r requirements.txt
    ```

    _If `requirements.txt` is missing, install manually:_

    ```bash
    pip install playwright custom-Tkinter
    ```

4.  **Install Playwright browsers**:
    ```bash
    playwright install chromium
    ```

## How to Get Your Cookies

Since the target site requires a login, you must provide your active session cookies.

1.  Log in to `berkarirojk.id` in your web browser.
2.  Open the document you want to download.
3.  Open **Developer Tools** (Press `F12` or right-click -> **Inspect**).
4.  Go to the **Console** tab.
5.  Type `document.cookie` and press **Enter**.
6.  Copy the entire string output (it will look like `'session_id=...; other_token=...'`).

> **Note**: Cookies expire after a while. If the script stops working, repeat these steps to get a fresh cookie string.

## Usage

### 1. Download a Single Document

To download a single PDF, provide the URL and your cookie string.

```bash
python download_pdf.py "https://ksatria.berkarirojk.id/kategori/tahap-2/materi/3" --cookies "YOUR_COPIED_COOKIES"
```

### 2. Download with a Custom Filename

By default, the script generates a filename from the URL. You can specify your own:

```bash
python download_pdf.py "https://ksatria.berkarirojk.id/kategori/tahap-2/materi/3" --cookies "YOUR_COPIED_COOKIES" --name "My_Document"
```

### 3. Batch Download (Multiple Files)

To download multiple documents at once:

1.  Create a text file (e.g., `urls.txt`) with one URL per line:

    ```text
    https://ksatria.berkarirojk.id/kategori/tahap-2/materi/3
    https://ksatria.berkarirojk.id/kategori/tahap-2/materi/4
    https://ksatria.berkarirojk.id/kategori/tahap-2/materi/5
    ```

2.  Run the script with the `--file` argument:
    ```bash
    python download_pdf.py --file urls.txt --cookies "YOUR_COPIED_COOKIES"
    ```

## Troubleshooting

### 4. Concurrent Downloads (Faster)

You can speed up the process by downloading multiple files at the same time using the `--concurrency` (or `-c`) flag.

```bash
python download_pdf.py --file urls.txt --cookies "YOUR_COOKIES" --concurrency 3
```

This will download 3 files at a time. Be careful not to set this too high (e.g., > 5) as it might overload your computer or get you blocked by the site.

## Troubleshooting

- **"Cookie Expired" or redirects to login**: usage login session has timed out. Get a new `document.cookie` string from your browser.
- **Incomplete PDF**: If the PDF is missing pages, try running it again. The script waits for the page to load, but slow internet connections might require longer wait times (you can adjust `wait_for_timeout` in `src/downloader.py`).
- **"Playwright not found"**: Ensure you activated your virtual environment (`source .venv/bin/activate`) and ran `pip install playwright`.
