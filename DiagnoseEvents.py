import time
import json
from playwright.sync_api import sync_playwright

def diagnose_event_page(url: str):
    """Diagnose a single event page to see what data is available"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()
        
        print(f"\n{'='*80}")
        print(f"DIAGNOSING: {url}")
        print(f"{'='*80}\n")
        
        page.goto(url, wait_until="domcontentloaded")
        time.sleep(8)
        
        # Wait for h1
        try:
            page.wait_for_selector("h1", timeout=5000)
        except:
            pass
        
        print("EXTRACTED DATA:")
        print("-" * 80)
        
        # 1. Event Name
        print("\n1. EVENT NAME:")
        name_selectors = [
            ("xpath=//*[@id='online-header-left']//h1", "XPath: online-header-left h1"),
            ("h1.mb-0", "h1.mb-0"),
            ("h1", "First h1 tag"),
        ]
        for selector, desc in name_selectors:
            try:
                elem = page.query_selector(selector)
                if elem:
                    text = elem.text_content()
                    print(f"   ✓ {desc}: '{text.strip() if text else 'EMPTY'}'")
                    break
            except:
                continue
        
        # 2. Date
        print("\n2. DATE:")
        date_elem = page.query_selector("span[content][data-localizer='ignore']")
        if date_elem:
            date_text = date_elem.text_content()
            content_attr = date_elem.get_attribute("content")
            print(f"   ✓ Date: '{date_text.strip() if date_text else 'EMPTY'}' [ISO: {content_attr}]")
        else:
            print("   ✗ Date element not found")
        
        # 3. Location
        print("\n3. LOCATION/VENUE:")
        venue_elem = page.query_selector("a[href*='/venue/']")
        if venue_elem:
            venue_text = venue_elem.text_content()
            print(f"   ✓ Venue link: '{venue_text.strip() if venue_text else 'EMPTY'}'")
        else:
            print("   ✗ Venue link not found - will use city detection")
        
        # 4. Description
        print("\n4. DESCRIPTION:")
        desc_elem = page.query_selector("span#paragraph")
        if desc_elem:
            desc_text = desc_elem.text_content()
            print(f"   ✓ span#paragraph: '{desc_text.strip()[:150] if desc_text else 'EMPTY'}...'")
        else:
            print("   ✗ span#paragraph not found")
        
        # 5. Organizer
        print("\n5. ORGANIZER:")
        org_selectors = [
            ("a#org-name.text-decoration-none", "a#org-name.text-decoration-none"),
            ("a#org-name", "a#org-name"),
            ("a[href*='/organizer/']", "a[href*='/organizer/']"),
        ]
        for selector, desc in org_selectors:
            elem = page.query_selector(selector)
            if elem:
                org_text = elem.text_content()
                print(f"   ✓ {desc}: '{org_text.strip() if org_text else 'EMPTY'}'")
                break
        else:
            print("   ✗ No organizer element found")
        
        # 6. Estimated Turnout
        print("\n6. ESTIMATED TURNOUT:")
        visitor_elem = page.query_selector("div#name_vis")
        if visitor_elem:
            visitor_text = visitor_elem.text_content()
            print(f"   ✓ div#name_vis: '{visitor_text.strip() if visitor_text else 'EMPTY'}'")
        else:
            turnout_elem = page.query_selector("a[href*='/visitors']")
            if turnout_elem:
                turnout_text = turnout_elem.text_content()
                print(f"   ✓ a[href*='/visitors']: '{turnout_text.strip() if turnout_text else 'EMPTY'}'")
            else:
                print("   ✗ No visitor/turnout element found")
        
        # 7. Page Title (to check if it's the right page)
        print("\n7. PAGE VALIDATION:")
        title = page.title()
        print(f"   Page Title: '{title}'")
        
        # Check if this looks like a valid event page
        if "10times.com" in title.lower() and "just a moment" not in title.lower():
            print("   ✓ Valid event page")
        else:
            print("   ⚠ WARNING: This might not be a valid event page!")
        
        # 8. Screenshot key elements
        print("\n8. PAGE STRUCTURE:")
        h1_count = len(page.query_selector_all("h1"))
        h2_count = len(page.query_selector_all("h2"))
        a_count = len(page.query_selector_all("a"))
        print(f"   h1 elements: {h1_count}")
        print(f"   h2 elements: {h2_count}")
        print(f"   Total links: {a_count}")
        
        print("\n" + "="*80)
        input("\nPress Enter to continue to next event...")
        browser.close()

def test_main_page_events():
    """Get event URLs from main page and test them"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()
        
        print("="*80)
        print("GETTING EVENT URLS FROM MAIN PAGE")
        print("="*80)
        
        url = "https://10times.com/india"
        page.goto(url, wait_until="domcontentloaded")
        time.sleep(10)
        
        # Scroll to load events
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        time.sleep(3)
        
        # Find event cards
        event_boxes = page.query_selector_all(".event-card")
        print(f"\nFound {len(event_boxes)} event cards")
        
        event_urls = []
        for idx, card in enumerate(event_boxes[:10], 1):  # Test first 10
            onclick = card.get_attribute("onclick")
            if not onclick:
                clickable = card.query_selector("[onclick]")
                if clickable:
                    onclick = clickable.get_attribute("onclick")
            
            if onclick:
                import re
                match = re.search(r"window\.open\(['\"]([^'\"]+)['\"]\)", onclick)
                if match:
                    event_url = match.group(1)
                    if not event_url.startswith("http"):
                        event_url = f"https://10times.com{event_url}"
                    
                    # Skip invalid URLs
                    skip_patterns = ["-in", "/city/", "/country/", "/industry/"]
                    if not any(pattern in event_url for pattern in skip_patterns):
                        event_urls.append(event_url)
                        print(f"  [{idx}] {event_url}")
        
        browser.close()
        return event_urls

if __name__ == "__main__":
    print("\n" + "="*80)
    print("EVENT DATA DIAGNOSTIC TOOL")
    print("="*80)
    print("\nThis tool will:")
    print("1. Get event URLs from the main India page")
    print("2. Open each event page")
    print("3. Show what data can be extracted")
    print("4. Identify problematic events")
    print("="*80 + "\n")
    
    # Get event URLs
    event_urls = test_main_page_events()
    
    if not event_urls:
        print("\n✗ No event URLs found!")
        exit()
    
    print(f"\n{'='*80}")
    print(f"Will diagnose {len(event_urls)} events")
    print(f"{'='*80}\n")
    input("Press Enter to start diagnosis...")
    
    # Diagnose each event
    for url in event_urls:
        diagnose_event_page(url)
    
    print("\n" + "="*80)
    print("✓ DIAGNOSIS COMPLETE!")
    print("="*80 + "\n")
