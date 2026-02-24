import os
import requests

def download_pdf(url: str, output_dir: str, filename_prefix: str = "paper") -> str:
    """Downloads a PDF from a given URL to output_dir. Returns the filepath."""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
        
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 NotebookLM-Sync-Agent"
        }
        response = requests.get(url, headers=headers, stream=True, timeout=15)
        response.raise_for_status()
        
        content_type = response.headers.get("Content-Type", "").lower()
        if "pdf" not in content_type and not url.endswith(".pdf"):
            print(f"[Download] Warning: URL {url} might not be a direct PDF link.")
            
        filename = f"{filename_prefix}.pdf"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    
        return filepath
    except Exception as e:
        print(f"[Download Error] Failed to download {url}: {e}")
        return None
