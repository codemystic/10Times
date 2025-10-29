import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    
    # Navigate
    print("1. Navigating to 10times.com/india...")
    page.goto("https://10times.com/india", wait_until="domcontentloaded")
    time.sleep(15)  # Wait for Cloudflare
    
    print(f"2. Page title: {page.title()}\n")
    
    # Click Business Events
    print("3. Clicking 'Business Events' filter...")
    try:
        filter_elem = page.query_selector("text=Business Events")
        if filter_elem:
            filter_elem.click()
            print("   ✓ Clicked\n")
            time.sleep(5)
    except:
        print("   ✗ Not found\n")
    
    # Click All
    print("4. Clicking 'All' option...")
    try:
        all_elem = page.query_selector("text=All")
        if all_elem:
            all_elem.click()
            print("   ✓ Clicked\n")
            time.sleep(5)
    except:
        print("   ✗ Not found\n")
    
    # Scroll
    print("5. Scrolling...")
    for i in range(5):
        page.evaluate("window.scrollBy(0, 1000)")
        time.sleep(1)
    
    page.screenshot(path="after_filters.png")
    
    # Check for different selectors
    print("\n6. Checking for event containers:\n")
    
    selectors = [
        "div.box",
        "div[class*='event']",
        "div[class*='card']",
        "div[class*='listing']",
        "tr[class*='event']",
        "table tbody tr",
        "a[href*='/et-']",  # Event links pattern
        "a[href*='/expo']"
    ]
    
    for selector in selectors:
        elements = page.query_selector_all(selector)
        print(f"  {selector}: {len(elements)} found")
        
        if len(elements) > 0 and len(elements) < 10:
            for idx, elem in enumerate(elements[:3], 1):
                text = elem.text_content()[:100] if elem.text_content() else "No text"
                print(f"    [{idx}] {text}")
    
    print("\n\n7. Looking for event links (href patterns)...")
    links = page.query_selector_all("a")
    event_links = []
    for link in links:
        href = link.get_attribute("href")
        if href and ("/et-" in href or "/expo" in href or "/conference" in href):
            event_links.append(href)
            if len(event_links) <= 5:
                print(f"  Found: {href}")
    
    print(f"\n  Total event-like links: {len(event_links)}")
    
    print("\n\nWaiting 20 seconds... (check the browser)")
    time.sleep(20)
    
    browser.close()
    print("\nDone! Check after_filters.png screenshot")
