import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    
    print("Loading https://10times.com/india...")
    page.goto("https://10times.com/india", wait_until="domcontentloaded")
    time.sleep(20)  # Wait for Cloudflare
    
    print(f"\nPage title: {page.title()}\n")
    
    # Scroll to load more events
    print("Scrolling...")
    for i in range(5):
        page.evaluate("window.scrollBy(0, 1000)")
        time.sleep(1)
    
    page.screenshot(path="looking_for_asia_labex.png")
    
    # Search for "Asia" or "Labex" in the page
    print("\nSearching for elements containing 'Asia' or 'Labex'...\n")
    
    # Try to find the text "Asia" or "Labex"
    asia_elements = page.query_selector_all("text=Asia")
    labex_elements = page.query_selector_all("text=Labex")
    
    print(f"Found {len(asia_elements)} elements with 'Asia'")
    print(f"Found {len(labex_elements)} elements with 'Labex'")
    
    # Try to find by partial text match
    all_text_elements = page.query_selector_all("*")
    
    print("\nLooking for 'Asia Labex' in all elements...")
    for elem in all_text_elements:
        text = elem.text_content()
        if text and ("Asia Labex" in text or "Asia" in text[:100]):
            # Get the tag name and classes
            tag = elem.evaluate("el => el.tagName")
            classes = elem.get_attribute("class") or ""
            parent = elem.evaluate("el => el.parentElement ? el.parentElement.tagName : 'none'")
            parent_class = elem.evaluate("el => el.parentElement ? el.parentElement.className : 'none'")
            
            # Find if it has a link
            link = elem.query_selector("a")
            href = ""
            if link:
                href = link.get_attribute("href") or ""
            
            print(f"\n  Found: {text[:80]}")
            print(f"    Tag: {tag}")
            print(f"    Class: {classes}")
            print(f"    Parent: {parent} (class: {parent_class})")
            if href:
                print(f"    Link: {href}")
            
            # Only show first 5 matches
            if len([e for e in all_text_elements if "Asia" in (e.text_content() or "")]) > 5:
                break
    
    # Try common event card selectors
    print("\n\nTrying common event card selectors:")
    selectors = [
        "article",
        "div[class*='card']",
        "div[class*='item']",
        "div[class*='list']",
        "li[class*='event']",
        ".event-card",
        ".event-item"
    ]
    
    for selector in selectors:
        elements = page.query_selector_all(selector)
        if len(elements) > 0:
            print(f"\n  {selector}: {len(elements)} found")
            # Check if first element contains event-like text
            if elements:
                text = elements[0].text_content()[:100]
                print(f"    First: {text}")
    
    print("\n\nWaiting 20 seconds... PLEASE look at the browser and tell me:")
    print("  1. Do you see 'Asia Labex' event card?")
    print("  2. Can you right-click on it and Inspect to see its HTML structure?")
    time.sleep(20)
    
    browser.close()
    print("\nDone! Check looking_for_asia_labex.png screenshot")
