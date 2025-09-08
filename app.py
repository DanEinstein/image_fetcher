import requests
import os
from urllib.parse import urlparse
import hashlib

def is_image_content(headers):
    content_type = headers.get('Content-Type', '')
    return content_type.startswith('image/')

def get_image_hash(content):
    return hashlib.sha256(content).hexdigest()

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Get URLs from user (comma or space separated)
    urls = input("Please enter image URLs (separated by commas or spaces): ")
    # Split by comma or space, strip whitespace
    url_list = [u.strip() for u in urls.replace(',', ' ').split() if u.strip()]
    
    # Create directory if it doesn't exist
    os.makedirs("Fetched_Images", exist_ok=True)
    
    # Load hashes of already downloaded images to prevent duplicates
    hash_set = set()
    for fname in os.listdir("Fetched_Images"):
        fpath = os.path.join("Fetched_Images", fname)
        try:
            with open(fpath, 'rb') as f:
                hash_set.add(get_image_hash(f.read()))
        except Exception:
            continue  # skip unreadable files

    for url in url_list:
        print(f"\nProcessing: {url}")
        try:
            # Security precaution: Only allow http(s) URLs
            parsed_url = urlparse(url)
            if parsed_url.scheme not in ('http', 'https'):
                print("✗ Skipping non-http(s) URL for safety.")
                continue

            # Fetch the image with safe headers
            headers = {
                "User-Agent": "UbuntuImageFetcher/1.0 (+https://ubuntu.com/)"
            }
            response = requests.get(url, timeout=10, headers=headers)
            response.raise_for_status()

            # Check important HTTP headers before saving
            if not is_image_content(response.headers):
                print("✗ Skipping: Content-Type is not an image.")
                continue

            # Check Content-Length (optional, for very large files)
            content_length = response.headers.get('Content-Length')
            if content_length and int(content_length) > 10 * 1024 * 1024:  # 10MB limit
                print("✗ Skipping: Image too large (>10MB).")
                continue

            # Check for duplicate images by hash
            img_hash = get_image_hash(response.content)
            if img_hash in hash_set:
                print("✗ Duplicate image detected. Skipping download.")
                continue
            hash_set.add(img_hash)

            # Extract filename from URL or generate one
            filename = os.path.basename(parsed_url.path)
            if not filename:
                filename = "downloaded_image.jpg"
            # Avoid overwriting files
            base, ext = os.path.splitext(filename)
            count = 1
            orig_filename = filename
            while os.path.exists(os.path.join("Fetched_Images", filename)):
                filename = f"{base}_{count}{ext}"
                count += 1

            # Save the image
            filepath = os.path.join("Fetched_Images", filename)
            with open(filepath, 'wb') as f:
                f.write(response.content)

            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}")

        except requests.exceptions.RequestException as e:
            print(f"✗ Connection error: {e}")
        except Exception as e:
            print(f"✗ An error occurred: {e}")

    print("\nAll done. Connection strengthened. Community enriched.")

if __name__ == "__main__":
    main()