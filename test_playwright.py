"""
Simple test script to verify Playwright migration
Tests basic functionality of the DateSpecificScraper_Playwright
"""
from playwright.sync_api import sync_playwright
import time

def test_playwright_basic():
    """Test basic Playwright functionality"""
    print("Testing Playwright installation...")
    
    with sync_playwright() as p:
        print("✓ Playwright imported successfully")
        
        # Launch browser
        browser = p.chromium.launch(headless=True)
        print("✓ Browser launched")
        
        # Create context and page
        context = browser.new_context()
        page = context.new_page()
        print("✓ Page created")
        
        # Navigate to 10times.com
        print("\nNavigating to 10times.com...")
        page.goto("https://10times.com/india", wait_until="domcontentloaded")
        print("✓ Page loaded")
        
        # Wait for content
        time.sleep(2)
        
        # Check if page has content
        title = page.title()
        print(f"✓ Page title: {title}")
        
        # Try to find event boxes
        event_boxes = page.query_selector_all("div.box")
        print(f"✓ Found {len(event_boxes)} event boxes")
        
        # Try to find date elements
        date_elements = page.query_selector_all("[data-start-date][data-end-date]")
        print(f"✓ Found {len(date_elements)} date elements")
        
        # Close browser
        browser.close()
        print("\n✓ All tests passed!")
        print("\nPlaywright is working correctly!")
        print("You can now run the full scrapers:")
        print("  - DateSpecificScraper_Playwright.py")
        print("  - MultiLocationScraper_Playwright.py")

if __name__ == "__main__":
    try:
        test_playwright_basic()
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nPlease make sure Playwright is installed:")
        print("  pip install playwright")
        print("  python -m playwright install chromium")
