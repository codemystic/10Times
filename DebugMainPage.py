import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    
    print("Loading https://10times.com/india...")
    page.goto("https://10times.com/india", wait_until="domcontentloaded")
    time.sleep(20)  # Wait for Cloudflare
    
    print(f"\nPage title: {page.title()}\n")
    
    # Scroll to load events
    for i in range(3):
        page.evaluate("window.scrollBy(0, 1000)")
        time.sleep(1)
    
    page.screenshot(path="main_page.png")
    
    print("Looking for event cards...\n")
    
    # Check for div.box
    boxes = page.query_selector_all("div.box")
    print(f"div.box: {len(boxes)} found")
    for idx, box in enumerate(boxes[:5], 1):
        text = box.text_content()[:150] if box.text_content() else ""
        links = box.query_selector_all("a")
        print(f"\n  Box {idx}:")
        print(f"    Text: {text}")
        print(f"    Links: {len(links)}")
        for link in links[:3]:
            href = link.get_attribute("href")
            link_text = link.text_content()[:50] if link.text_content() else ""
            print(f"      - {href} ({link_text})")
    
    # Look for headings with event names
    print("\n\nLooking for event headings (h1-h4)...\n")
    headings = page.query_selector_all("h1, h2, h3, h4")
    event_headings = []
    for h in headings[:30]:
        text = h.text_content()
        if text and len(text) > 5 and len(text) < 100:
            # Check if it has a link
            link = h.query_selector("a")
            if link:
                href = link.get_attribute("href")
                if href and "/" in href:
                    event_headings.append((text.strip(), href))
    
    print("Potential event headings with links:")
    for text, href in event_headings[:10]:
        print(f"  - {text[:50]}")
        print(f"    Link: {href}")
    
    print("\n\nWaiting 15 seconds... check the browser")
    time.sleep(15)
    
    browser.close()
    print("\nDone! Check main_page.png screenshot")
