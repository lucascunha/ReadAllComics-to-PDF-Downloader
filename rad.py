"""
COMPLETE SOLUTION FOR READALLCOMICS WITH CLOUDFLARE

This file replaces the original rad.py.
Install required dependencies:
    pip install cloudscraper pillow fpdf beautifulsoup4

IMPORTANT: URLs must follow this format:
    https://readallcomics.com/comic-name-number-year/
    Example: https://readallcomics.com/absolute-batman-001-2024/
"""
from os import makedirs
import cloudscraper  # NEW: Bypass Cloudflare
from bs4 import BeautifulSoup as BS
from fpdf import FPDF
from PIL import Image
import os
import time

from status.status import Status, get_status_length
from flask_socketio import SocketIO

DEBUG = True
PDF_H = 300
PDF_W = 200

PROGRESS_BAR_LEN = 50
STATUS_LEN = get_status_length() + 1
NUM_STEPS = len(Status)
STEP_SIZE = PROGRESS_BAR_LEN // NUM_STEPS


def main(url: str, name: str, socketio: SocketIO, callback=None):
    """Main method that processes the provided URL."""
    return handle_entry(url=url, name=name, socketio=socketio, callback=callback)


def make_progress_bar(current: int, max_len: int, step: int) -> str:
    perc = step * STEP_SIZE + (STEP_SIZE * current) // max_len
    return f"[{('|'*perc).ljust(PROGRESS_BAR_LEN)}]"


def make_status_string(
    current_status: Status,
    step_num: int,
    title: str,
    current_progress: int,
    max_progress: int,
) -> str:
    res = (
        title.ljust(40)
        + current_status.value.center(STATUS_LEN)
        + make_progress_bar(current_progress, max_progress, step_num)
    )
    return res


def validate_url(url: str) -> bool:
    """Validate if the URL belongs to readallcomics.com"""
    valid_domains = ['readallcomics.com', 'www.readallcomics.com']
    from urllib.parse import urlparse
    parsed = urlparse(url)
    return parsed.netloc in valid_domains


def find_comic_images(soup: BS) -> list:
    """
    Locate comic images on the ReadAllComics page.
    Based on the current site structure (2024).
    """
    # Specific selectors for ReadAllComics
    selectors = [
        "div.chapter-container img",  # Common structure
        "div.reading-content img",
        ".entry-content img",
        "article img",
        "#comic-container img",
        "div[class*='page'] img",
        "center img",  # Fallback for older structure
        "img[src*='cdn']",
    ]
    
    print(f"\n{'='*70}")
    print(f"🔍 Looking for images on the page...")
    print(f"{'='*70}")
    
    for selector in selectors:
        pages = soup.select(selector)
        if pages:
            # Filter valid images
            filtered = []
            for img in pages:
                src = img.get('src', '') or img.get('data-src', '')
                if not src:
                    continue
                    
                # Ignore logos, icons, ads
                if any(skip in src.lower() for skip in 
                       ['logo', 'icon', 'avatar', 'banner', 'ad-', 'ads', 
                        'button', 'social', 'favicon', 'header', 'footer']):
                    continue
                
                # Comic images are usually large
                width = img.get('width', '')
                if width and width.isdigit() and int(width) < 300:
                    continue
                    
                filtered.append(img)
            
            if len(filtered) >= 2:
                print(f"✅ Found {len(filtered)} valid images with '{selector}'")
                return filtered
            elif filtered:
                print(f"⚠️  {len(filtered)} images with '{selector}' (less than 2)")
    
    # Debug: show page structure
    print(f"\n{'='*70}")
    print(f"❌ No images found! Debug info:")
    print(f"{'='*70}")
    
    all_imgs = soup.find_all('img', limit=15)
    print(f"\nTotal <img> tags on the page: {len(soup.find_all('img'))}")
    print(f"\nFirst 15 images:")
    for i, img in enumerate(all_imgs, 1):
        src = img.get('src', 'N/A')[:100]
        classes = img.get('class', [])
        print(f"{i}. src: {src}")
        print(f"   class: {classes}")
        print(f"   attrs: {list(img.attrs.keys())}\n")
    
    return []


def handle_entry(url: str, name: str, socketio: SocketIO, callback=None) -> str:
    """
    Download and convert a comic into a PDF file.
    """
    url = url.strip()
    name = name.strip()
    clean_name = name.replace(" ", "_")
    
    # Create required directories
    makedirs(f"imgs/{clean_name}", exist_ok=True)
    makedirs("pdfs", exist_ok=True)
    
    print(f"\n{'='*70}")
    print(f"📚 Starting download: {name}")
    print(f"🔗 URL: {url}")
    print(f"{'='*70}\n")
    
    # Validate URL
    if not validate_url(url):
        raise AssertionError(
            "Invalid URL! Use a readallcomics.com URL\n"
            "Example: https://readallcomics.com/comic-name-001-2024/"
        )
    
    # Create scraper with Cloudflare bypass
    scraper = cloudscraper.create_scraper(
        browser={
            'browser': 'chrome',
            'platform': 'windows',
            'mobile': False
        },
        delay=10  # Delay to avoid rate limiting
    )
    
    try:
        print("🔄 Accessing page (may take longer due to Cloudflare)...")
        response = scraper.get(url, timeout=30)
        
        if response.status_code == 404:
            raise AssertionError(
                f"❌ Page not found (404)!\n"
                f"Check if the URL is correct: {url}\n"
                f"Open the site in a browser and copy the exact URL."
            )
        
        response.raise_for_status()
        print(f"✅ Page accessed successfully! (Status: {response.status_code})")
        
    except Exception as e:
        print(f"❌ Error accessing URL: {e}")
        raise AssertionError(
            f"Could not access the page.\n"
            f"Error: {e}\n"
            f"Try opening the URL in your browser to verify it exists."
        )
    
    soup = BS(response.content, "html.parser")
    
    # Search for images
    pages = find_comic_images(soup)
    
    if not pages or len(pages) < 2:
        # Save HTML to debug
        with open(f"debug_{clean_name}.html", "w", encoding="utf-8") as f:
            f.write(soup.prettify())
        
        raise AssertionError(
            f"❌ Insufficient images found: {len(pages)}\n"
            f"HTML saved at: debug_{clean_name}.html\n"
            f"Possible causes:\n"
            f"  1. This page is not a comic reader page\n"
            f"  2. The comic hasn’t been uploaded to the site yet\n"
            f"  3. The site structure changed\n"
            f"Tip: Open the URL in a browser and check if the pages appear."
        )
    
    num_pages = len(pages) - 1
    stored_page_paths = []
    
    print(f"\n✅ {len(pages)} pages found. Starting download...\n")
    
    # Download images
    for page_num, page in enumerate(pages):
        try:
            socketio.emit('progress', {
                'progress': page_num / num_pages, 
                'status': Status.DOWNLOADING.value, 
                'name': name
            })
            
            print(
                make_status_string(
                    Status.DOWNLOADING, 0, name, page_num, num_pages
                ),
                end="\r",
            )
            
            # Get image URL
            img_src = page.get("src") or page.get("data-src")
            if not img_src:
                print(f"\n⚠️  Page {page_num} has no src, skipping...")
                continue
            
            # Normalize URL
            if img_src.startswith('//'):
                img_src = 'https:' + img_src
            elif img_src.startswith('/'):
                from urllib.parse import urlparse
                parsed = urlparse(url)
                img_src = f"{parsed.scheme}://{parsed.netloc}{img_src}"
            
            # Download with retry
            max_retries = 3
            for retry in range(max_retries):
                try:
                    img_response = scraper.get(img_src, timeout=30)
                    img_response.raise_for_status()
                    break
                except Exception as e:
                    if retry < max_retries - 1:
                        time.sleep(2)
                        continue
                    else:
                        raise
            
            # Save image
            fname = f"imgs/{clean_name}/{page_num}.jpg"
            with open(fname, "wb") as page_file:
                page_file.write(img_response.content)
            
            stored_page_paths.append(fname)
            time.sleep(0.5)  # Gentle rate limiting
            
        except Exception as e:
            print(f"\n⚠️  Error downloading page {page_num}: {e}")
            continue
    
    if len(stored_page_paths) < 2:
        raise AssertionError(
            f"❌ Download failed! Only {len(stored_page_paths)} pages downloaded.\n"
            f"Check your connection and try again."
        )
    
    print(f"\n✅ {len(stored_page_paths)} pages downloaded successfully!\n")
    
    # Image processing
    to_rotate_imgs = []
    images: list[tuple[Image.Image, int]] = []
    
    for i, path in enumerate(stored_page_paths):
        socketio.emit('progress', {
            'progress': i / num_pages, 
            'status': Status.CROPPING.value, 
            'name': name
        })
        img = Image.open(path)
        images.append((img, i))
        if img.width > img.height:
            to_rotate_imgs.append(i)
    
    # Final validation
    if len(images) < 2:
        raise AssertionError(f"Processing failed: only {len(images)} valid images")
    
    # Cropping (banner removal)
    height_a = images[1][0].height
    width_a = images[1][0].width
    i = 0
    
    while (
        i < len(images)
        and ((wdiff := abs(images[i][0].width - width_a)) < 30 or wdiff > 100)
        and ((hdiff := abs(images[i][0].height - height_a)) < 50 or hdiff > 200)
    ):
        i += 1

    if i < len(images):
        if images[i] and width_a == images[i][0].width:
            height_b = images[i][0].height
            actual_height = min(height_a, height_b)
            banner_height = max(height_a, height_b)
            
            if actual_height != banner_height:
                crop_count = 0
                for image, indx in images:
                    print(
                        make_status_string(Status.CROPPING, 1, name, indx, num_pages),
                        end="\r",
                    )
                    if image.height == banner_height:
                        crop_count += 1
                        image = image.crop((0, 0, image.width, actual_height))
                        fname = stored_page_paths[indx]
                        image.save(fname)
                    image.close()
                if DEBUG:
                    print(f"\n🔧 {crop_count} images cropped (banners removed)")
                    
        elif height_a == images[i][0].height:
            width_b = images[i][0].width
            banner_height = 50
            banner_width = min(width_a, width_b)
            crop_count = 0
            
            for image, indx in images:
                if indx in to_rotate_imgs:
                    continue
                print(
                    make_status_string(Status.CROPPING, 1, name, indx, num_pages),
                    end="\r",
                )
                if image.width == banner_width:
                    crop_count += 1
                    image = image.crop(
                        (0, 0, image.width, image.height - banner_height)
                    )
                    fname = stored_page_paths[indx]
                    image.save(fname)
                image.close()
            if DEBUG and crop_count > 0:
                print(f"\n🔧 {crop_count} images cropped (side banners)")
    else:
        for image, _ in images:
            image.close()
        if DEBUG:
            print("ℹ️  No banners detected")

    # Create PDF
    pdf = FPDF("P", "mm", (PDF_W, PDF_H))
    landscape_offset_x = (PDF_H - PDF_W * (4 / 3)) / 2

    for i, stored_path in enumerate(stored_page_paths):
        socketio.emit('progress', {
            'progress': i / num_pages, 
            'status': Status.ADDING_PAGES.value, 
            'name': name
        })
        print(
            make_status_string(Status.ADDING_PAGES, 2, name, i, num_pages),
            end="\r",
        )
        
        if i in to_rotate_imgs:
            pdf.add_page(orientation="L")
            pdf.image(name=stored_path, x=landscape_offset_x, y=0, h=PDF_W)
        else:
            pdf.add_page()
            pdf.image(name=stored_path, x=0, y=0, h=PDF_H)
    
    print(make_status_string(Status.EXPORTING, 3, name, 0, 1), end="\r")
    socketio.emit('progress', {
        'progress': 1, 
        'status': Status.EXPORTING.value, 
        'name': name
    })

    pdf_path = f"pdfs/{name}.pdf"
    pdf.output(pdf_path)
    
    print(make_status_string(Status.COMPLETE, 4, name, 1, 1))
    socketio.emit('progress', {
        'progress': 1, 
        'status': Status.COMPLETE.value, 
        'name': name
    })
    
    print(f"\n✅ PDF created successfully: {pdf_path}")
    print(f"📄 Total pages: {len(stored_page_paths)}\n")

    if callback is not None:
        callback(pdf_path)

    return pdf_path


if __name__ == "__main__":
    # Standalone test
    print("Test mode - paste the comic URL:")
    test_url = input("URL: ").strip()
    test_name = input("File name: ").strip()
    
    if test_url and test_name:
        try:
            result = main(test_url, test_name, None, None)
            print(f"\n🎉 Success! PDF: {result}")
        except Exception as e:
            print(f"\n❌ Error: {e}")
