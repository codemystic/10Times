import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    
    # Navigate
    print("Navigating to 10times.com/india...")
    page.goto("https://10times.com/india", wait_until="domcontentloaded")
    time.sleep(15)  # Wait for Cloudflare
    
    print(f"Page title: {page.title()}")
    
    # Take screenshot
    page.screenshot(path="after_load.png")
    
    # Check if table exists
    table = page.query_selector("#listing-events")
    if table:
        print("\n✓ Found table #listing-events")
        
        # Count rows
        rows = page.query_selector_all("#listing-events tbody tr")
        print(f"✓ Found {len(rows)} rows in table")
        
        # Check first few rows
        for i in range(1, min(6, len(rows) + 1)):
            xpath = f"//*[@id='listing-events']/tbody/tr[{i}]/td[2]"
            cell = page.query_selector(f"xpath={xpath}")
            if cell:
                text = cell.text_content()
                link = cell.query_selector("a")
                print(f"\nRow {i}:")
                print(f"  Text: {text[:100] if text else 'None'}")
                print(f"  Has link: {link is not None}")
                if link:
                    href = link.get_attribute("href")
                    print(f"  Link: {href}")
    else:
        print("\n✗ No table found with id='listing-events'")
        print("\nLooking for other table structures...")
        
        tables = page.query_selector_all("table")
        print(f"Found {len(tables)} tables on page")
        
        for idx, table in enumerate(tables[:3]):
            table_id = table.get_attribute("id")
            table_class = table.get_attribute("class")
            print(f"\nTable {idx+1}: id='{table_id}' class='{table_class}'")
    
    print("\n\nWaiting 10 seconds... (check the browser)")
    time.sleep(10)
    
    browser.close()
    print("Done!")
