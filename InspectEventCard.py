import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    
    print("Loading https://10times.com/india...")
    page.goto("https://10times.com/india", wait_until="domcontentloaded")
    time.sleep(20)
    
    # Scroll
    for i in range(3):
        page.evaluate("window.scrollBy(0, 1000)")
        time.sleep(1)
    
    # Get first event card
    event_cards = page.query_selector_all(".event-card")
    print(f"\nFound {len(event_cards)} event cards")
    
    if event_cards:
        print("\n=== Inspecting FIRST event card (should be Asia Labex) ===\n")
        first_card = event_cards[0]
        
        # Get all text
        card_text = first_card.text_content()
        print(f"Card text:\n{card_text[:200]}\n")
        
        # Get all links
        links = first_card.query_selector_all("a")
        print(f"Found {len(links)} links in this card:\n")
        
        for idx, link in enumerate(links, 1):
            href = link.get_attribute("href")
            text = link.text_content()
            print(f"  Link {idx}:")
            print(f"    Text: {text[:80] if text else 'None'}")
            print(f"    Href: {href}\n")
        
        # Try to find event name heading
        headings = first_card.query_selector_all("h1, h2, h3, h4, h5")
        print(f"\nFound {len(headings)} headings:\n")
        for idx, h in enumerate(headings, 1):
            text = h.text_content()
            print(f"  Heading {idx}: {text}")
        
        # Get HTML structure
        print("\n=== HTML Structure ===")
        html = first_card.evaluate("el => el.outerHTML")
        print(html[:500])
    
    print("\n\nWaiting 20 seconds... Please:")
    print("  1. Look at the browser")
    print("  2. Right-click on 'Asia Labex' event name")
    print("  3. Click 'Inspect'")
    print("  4. Tell me the HTML element and href of the link!")
    time.sleep(20)
    
    browser.close()
