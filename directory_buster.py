import requests
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urljoin
from datetime import datetime

# Colors for output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"

found_urls = []
lock = None  # We'll use a simple print approach instead

def check_directory(base_url, word, timeout=5):
    """Check if a directory/file exists on the target."""
    url = urljoin(base_url, word)
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36"}
        r = requests.get(url, timeout=timeout, headers=headers, allow_redirects=False)
        
        if r.status_code in [200, 301, 302, 307, 403, 401, 500]:
            size = len(r.content)
            if r.status_code == 200:
                color = GREEN
            elif r.status_code in [301, 302, 307]:
                color = CYAN
            elif r.status_code == 403:
                color = YELLOW
            else:
                color = RED
            
            redirect = ""
            if "Location" in r.headers:
                redirect = f" -> {r.headers['Location']}"
            
            print(f"{color}[{r.status_code}]{RESET} /{word:30s} ({size:7d} bytes){redirect}")
            found_urls.append((word, r.status_code, size, redirect))
            return True
    except requests.exceptions.ConnectionError:
        pass
    except requests.exceptions.Timeout:
        pass
    except Exception:
        pass
    return False

def main():
    print("=== Web Directory Brute Forcer ===\n")
    
    base_url = input("Enter target URL (e.g., http://example.com): ").strip()
    if not base_url.endswith("/"):
        base_url += "/"
    
    wordlist_file = input("Enter wordlist file path (or press Enter for default): ").strip()
    threads = input("Number of threads (default 20): ").strip()
    threads = int(threads) if threads else 20
    
    # Default wordlist if none provided
    if not wordlist_file:
        print("[*] Using default wordlist (common.txt)")
        # Create a small built-in wordlist
        words = [
            "admin", "login", "wp-admin", "administrator", "backup",
            "config", "db", "phpmyadmin", "images", "css", "js",
            "uploads", "download", "files", "assets", "private",
            "secret", "test", "dev", "api", "v1", "v2",
            ".git", ".env", ".htaccess", "robots.txt", "sitemap.xml",
            "index.php", "index.html", "dashboard", "panel", "cpanel",
            "wp-content", "wp-includes", "wp-login.php", "xmlrpc.php",
            "server-status", "cgi-bin", "tmp", "log", "logs"
        ]
    else:
        try:
            with open(wordlist_file, "r") as f:
                words = [line.strip() for line in f if line.strip()]
            print(f"[*] Loaded {len(words)} words from {wordlist_file}")
        except FileNotFoundError:
            print(f"[-] File not found: {wordlist_file}")
            return
    
    print(f"[*] Target: {base_url}")
    print(f"[*] Threads: {threads}")
    print(f"[*] Started: {datetime.now()}\n")
    
    # Run the brute force
    completed = 0
    total = len(words)
    
    with ThreadPoolExecutor(max_workers=threads) as executor:
        futures = {executor.submit(check_directory, base_url, w): w for w in words}
        for future in as_completed(futures):
            completed += 1
            # Show progress every 10%
            if completed % max(1, total // 10) == 0:
                print(f"\n[*] Progress: {completed}/{total} ({completed*100//total}%)\n")
    
    print(f"\n[*] Scan completed: {datetime.now()}")
    print(f"[*] Found {len(found_urls)} items")
    
    # Save results
    with open("buster_results.txt", "w") as f:
        f.write(f"Target: {base_url}\n")
        f.write(f"Date: {datetime.now()}\n")
        f.write(f"Found: {len(found_urls)} items\n\n")
        for word, status, size, redirect in found_urls:
            f.write(f"[{status}] /{word} ({size} bytes){redirect}\n")
    
    print(f"[*] Results saved to buster_results.txt")
    
    # Show summary
    if found_urls:
        print(f"\n=== Summary ===")
        for word, status, size, redirect in found_urls:
            print(f"  [{status}] /{word}")

if __name__ == "__main__":
    main()