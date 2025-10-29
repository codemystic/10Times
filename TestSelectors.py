import time
from playwright.sync_api import sync_playwright

def test_event_selectors(url: str):
    """Test multiple selectors on a single event page to find the best ones"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()
        
        print(f"\n{'='*80}")
        print(f"Testing URL: {url}")
        print(f"{'='*80}\n")
        
        page.goto(url, wait_until="domcontentloaded")
        time.sleep(8)
        
        # Test Event Name selectors
        print("1. EVENT NAME SELECTORS:")
        print("-" * 80)
        selectors = [
            ("h1.mb-0", "h1.mb-0"),
            ("XPath: online-header-left h1", "xpath=//*[@id='online-header-left']//h1"),
            ("First h1", "h1"),
            ("h1 with event-title class", "h1.event-title, h1[class*='title']"),
        ]
        for desc, sel in selectors:
            try:
                elem = page.query_selector(sel)
                if elem:
                    text = elem.text_content()
                    print(f"✓ {desc}: '{text.strip()[:80] if text else 'EMPTY'}'")
                else:
                    print(f"✗ {desc}: NOT FOUND")
            except Exception as e:
                print(f"✗ {desc}: ERROR - {str(e)[:50]}")
        
        # Test Date selectors
        print("\n2. DATE SELECTORS:")
        print("-" * 80)
        date_selectors = [
            ("span[content][data-localizer='ignore']", "span[content][data-localizer='ignore']"),
            ("span with content attr", "span[content]"),
            ("Any date span", "span:has-text('2025'), span:has-text('2024')"),
        ]
        for desc, sel in date_selectors:
            try:
                elem = page.query_selector(sel)
                if elem:
                    text = elem.text_content()
                    content_attr = elem.get_attribute("content")
                    print(f"✓ {desc}: '{text.strip() if text else 'EMPTY'}' [content={content_attr}]")
                else:
                    print(f"✗ {desc}: NOT FOUND")
            except Exception as e:
                print(f"✗ {desc}: ERROR - {str(e)[:50]}")
        
        # Test Location selectors
        print("\n3. LOCATION/VENUE SELECTORS:")
        print("-" * 80)
        location_selectors = [
            ("venue link", "a[href*='/venue/']"),
            ("location icon + text", ".location, [class*='location'], [class*='venue']"),
            ("city name in span", "span:has-text('Mumbai'), span:has-text('Delhi'), span:has-text('Bangalore')"),
        ]
        for desc, sel in location_selectors:
            try:
                elem = page.query_selector(sel)
                if elem:
                    text = elem.text_content()
                    print(f"✓ {desc}: '{text.strip()[:50] if text else 'EMPTY'}'")
                else:
                    print(f"✗ {desc}: NOT FOUND")
            except Exception as e:
                print(f"✗ {desc}: ERROR - {str(e)[:50]}")
        
        # Test Description selectors
        print("\n4. DESCRIPTION SELECTORS:")
        print("-" * 80)
        desc_selectors = [
            ("span#paragraph", "span#paragraph"),
            ("description class", ".description, [class*='description']"),
            ("about section", "#about, .about, [id*='about']"),
            ("First p tag", "p"),
        ]
        for desc, sel in desc_selectors:
            try:
                elem = page.query_selector(sel)
                if elem:
                    text = elem.text_content()
                    print(f"✓ {desc}: '{text.strip()[:100] if text else 'EMPTY'}...'")
                else:
                    print(f"✗ {desc}: NOT FOUND")
            except Exception as e:
                print(f"✗ {desc}: ERROR - {str(e)[:50]}")
        
        # Test Organizer selectors
        print("\n5. ORGANIZER SELECTORS:")
        print("-" * 80)
        org_selectors = [
            ("a#org-name", "a#org-name"),
            ("organizer link", "a[href*='/organizer/']"),
            ("org-name class", ".org-name, [class*='organizer']"),
        ]
        for desc, sel in org_selectors:
            try:
                elem = page.query_selector(sel)
                if elem:
                    text = elem.text_content()
                    print(f"✓ {desc}: '{text.strip()[:60] if text else 'EMPTY'}'")
                else:
                    print(f"✗ {desc}: NOT FOUND")
            except Exception as e:
                print(f"✗ {desc}: ERROR - {str(e)[:50]}")
        
        # Test Estimated Turnout selectors
        print("\n6. ESTIMATED TURNOUT SELECTORS:")
        print("-" * 80)
        turnout_selectors = [
            ("a[href*='/visitors']", "a[href*='/visitors']"),
            ("visitors link with class", "a[href*='/visitors'][class*='text-decoration-none']"),
            ("Any visitors text", ":text('visitors'), :text('Visitors'), :text('attendees')"),
        ]
        for desc, sel in turnout_selectors:
            try:
                elem = page.query_selector(sel)
                if elem:
                    text = elem.text_content()
                    print(f"✓ {desc}: '{text.strip()[:60] if text else 'EMPTY'}'")
                else:
                    print(f"✗ {desc}: NOT FOUND")
            except Exception as e:
                print(f"✗ {desc}: ERROR - {str(e)[:50]}")
        
        # Test Event Type detection
        print("\n7. EVENT TYPE DETECTION:")
        print("-" * 80)
        page_text = page.text_content("body").lower()
        keywords = {
            "Conference": ["conference", "summit", "symposium"],
            "Workshop": ["workshop", "seminar", "training"],
            "Exhibition": ["exhibition", "expo", "fair", "show"],
            "Trade Show": ["trade show", "trade fair"],
        }
        found_types = []
        for event_type, kwords in keywords.items():
            for kw in kwords:
                if kw in page_text:
                    found_types.append(f"{event_type} ('{kw}')")
                    break
        if found_types:
            print(f"✓ Detected types: {', '.join(found_types)}")
        else:
            print("✗ No event type keywords found")
        
        print("\n" + "="*80)
        input("\nPress Enter to close browser and test next URL...")
        browser.close()

if __name__ == "__main__":
    # Test multiple event pages
    test_urls = [
        "https://10times.com/asia-labex",
        "https://10times.com/et-acetech-mumbai",
        "https://10times.com/auto-ev-bharat",
    ]
    
    print("\n" + "="*80)
    print("EVENT SELECTOR TESTING TOOL")
    print("="*80)
    print("\nThis will test multiple selectors on different event pages")
    print("to find the most reliable extraction methods.\n")
    
    for url in test_urls:
        test_event_selectors(url)
    
    print("\n" + "="*80)
    print("✓ TESTING COMPLETE!")
    print("="*80 + "\n")
