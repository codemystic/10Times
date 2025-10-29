import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    
    print("Loading https://10times.com/india...")
    page.goto("https://10times.com/india", wait_until="domcontentloaded")
    time.sleep(20)
    
    # Scroll
    for i in range(5):
        page.evaluate("window.scrollBy(0, 1000)")
        time.sleep(1)
    
    print("\n\nLooking for ALL links that might be events...\n")
    
    all_links = page.query_selector_all("a")
    event_links = []
    
    for link in all_links:
        href = link.get_attribute("href")
        text = link.text_content()
        
        if href and text:
            text = text.strip()
            # Skip empty, short, or navigation texts
            if len(text) < 5 or len(text) > 100:
                continue
            
            # Skip obvious navigation
            if text in ["Events", "Companies", "Experts", "Trade Shows", "Conferences", "Sign in"]:
                continue
            
            # Look for event-like links
            if href.startswith("/") and href not in ["/events", "/company", "/experts", "/india"]:
                if not any(x in href for x in ["/visitors", "/reviews", "/organizer"]):
                    event_links.append((text, href))
    
    print(f"Found {len(event_links)} potential event links:\n")
    for text, href in event_links[:20]:
        print(f"  - {text}")
        print(f"    → {href}\n")
    
    print(f"\n\nWaiting 15 seconds...")
    time.sleep(15)
    
    browser.close()
