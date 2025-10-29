import time
import json
import csv
from typing import Dict, List, Any
from playwright.sync_api import sync_playwright, Page, TimeoutError as PlaywrightTimeoutError

def scrape_10times_events(headless: bool = False) -> Dict[str, Any]:
    """
    Complete workflow scraper for 10times.com India events
    """
    with sync_playwright() as p:
        try:
            print("="*60)
            print("Starting 10times.com Event Scraper")
            print("="*60)
            
            # Launch browser
            print("\n[1/7] Launching browser...")
            browser = p.chromium.launch(headless=headless)
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page = context.new_page()
            
            # Navigate to main India page
            url = "https://10times.com/india"
            print(f"\n[2/7] Navigating to {url}...")
            page.goto(url, wait_until="domcontentloaded")
            
            # Wait for page load and Cloudflare
            try:
                page.wait_for_load_state("networkidle", timeout=15000)
            except:
                pass
            
            time.sleep(10)  # Wait for Cloudflare
            
            # Check if Cloudflare is blocking
            if "Just a moment" in page.title():
                print("\n[2/7] Waiting for Cloudflare protection...")
                time.sleep(15)
            
            print(f"[2/7] Page loaded: {page.title()}")
            
            # NO FILTERS - Just scrape visible events directly
            print("\n[3/7] Proceeding without filters to scrape all visible events")
            
            # PAGINATION: Collect events from all pages
            all_event_cards = []
            current_page = 1
            max_pages = 50  # Safety limit
            
            print("\n[4/7] Collecting event cards from all pages...")
            
            while current_page <= max_pages:
                print(f"\n  Processing page {current_page}...")
                
                # Scroll page to load all events on current page
                last_height = page.evaluate("document.body.scrollHeight")
                scroll_count = 0
                
                while scroll_count < 5:  # Limit scrolls per page
                    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    scroll_count += 1
                    time.sleep(2)
                    
                    new_height = page.evaluate("document.body.scrollHeight")
                    if new_height == last_height:
                        break
                    last_height = new_height
                
                time.sleep(3)
                
                # Find event cards on current page
                event_boxes = page.query_selector_all(".event-card")
                page_event_count = 0
                
                for box in event_boxes:
                    link = box.query_selector("a")
                    if link:
                        href = link.get_attribute("href")
                        if href and not any(x in href for x in ["/visitors", "/reviews", "/organizer"]):
                            # Check if we already have this card (avoid duplicates)
                            onclick = box.get_attribute("onclick")
                            if not onclick:
                                clickable = box.query_selector("[onclick]")
                                if clickable:
                                    onclick = clickable.get_attribute("onclick")
                            
                            if onclick and onclick not in [c.get("onclick") for c in all_event_cards]:
                                all_event_cards.append({"card": box, "onclick": onclick})
                                page_event_count += 1
                
                print(f"  Found {page_event_count} new events on page {current_page} (Total: {len(all_event_cards)})")
                
                # Look for pagination - check if there's a "Next" button or page number links
                next_button = page.query_selector("a.next, a[rel='next'], button:has-text('Next'), a:has-text('Next')")
                
                if not next_button:
                    # Try finding numbered page links
                    page_links = page.query_selector_all(".pagination a, .paging a, a[href*='page=']")
                    if page_links:
                        # Look for current page + 1
                        next_page_found = False
                        for link in page_links:
                            link_text = link.text_content()
                            if link_text and link_text.strip().isdigit():
                                if int(link_text.strip()) == current_page + 1:
                                    next_button = link
                                    next_page_found = True
                                    break
                        
                        if not next_page_found:
                            print(f"  No more pages found. Stopping at page {current_page}.")
                            break
                    else:
                        print(f"  No pagination controls found. Stopping at page {current_page}.")
                        break
                
                # Check if next button is disabled
                if next_button:
                    is_disabled = next_button.get_attribute("disabled") or "disabled" in (next_button.get_attribute("class") or "")
                    if is_disabled:
                        print(f"  Next button disabled. Reached last page.")
                        break
                    
                    try:
                        print(f"  Navigating to page {current_page + 1}...")
                        next_button.click()
                        time.sleep(5)  # Wait for page to load
                        
                        # Wait for page load
                        try:
                            page.wait_for_load_state("networkidle", timeout=10000)
                        except:
                            pass
                        
                        current_page += 1
                    except Exception as e:
                        print(f"  Error clicking next page: {str(e)[:50]}")
                        break
                else:
                    print(f"  No next page button found. Stopping at page {current_page}.")
                    break
            
            print(f"\n[4/7] Collected {len(all_event_cards)} total events from {current_page} pages")
            
            # Find all event cards/rows
            print("\n[5/7] Processing collected event cards...")
            print(f"[5/7] Will process ALL {len(all_event_cards)} events from {current_page} pages")
            
            # Scrape each event
            print("\n[6/7] Scraping events from detail pages...")
            all_events = []
            
            for idx, event_card_data in enumerate(all_event_cards, 1):  # Process ALL events
                try:
                    onclick = event_card_data["onclick"]
                    
                    if not onclick:
                        continue
                    
                    # Extract URL from onclick="window.open('URL')" 
                    import re
                    match = re.search(r"window\.open\(['\"]([^'\"]+)['\"]\)", onclick)
                    if not match:
                        continue
                    
                    event_url = match.group(1)
                    
                    # Make full URL if needed
                    if not event_url.startswith("http"):
                        if event_url.startswith("/"):
                            event_url = f"https://10times.com{event_url}"
                        else:
                            event_url = f"https://10times.com/{event_url}"
                    
                    # Skip invalid URLs (city pages, static pages, etc.)
                    skip_patterns = ["-in", "/city/", "/country/", "/industry/", "/trade-fairs", "/conferences"]
                    if any(pattern in event_url for pattern in skip_patterns):
                        print(f"  [{idx}] Skipped (not an event): {event_url}")
                        continue
                    
                    print(f"\n  [{idx}] Opening: {event_url}")
                    
                    # Open event detail page
                    event_page = context.new_page()
                    event_page.goto(event_url, wait_until="domcontentloaded")
                    
                    try:
                        event_page.wait_for_load_state("networkidle", timeout=10000)
                    except:
                        pass
                    
                    # ENHANCED CLOUDFLARE DETECTION AND HANDLING
                    max_cloudflare_retries = 3
                    is_cloudflare = False
                    
                    for retry in range(max_cloudflare_retries):
                        page_title = event_page.title()
                        page_content = event_page.content()
                        
                        # Check multiple Cloudflare indicators
                        is_cloudflare = (
                            "Just a moment" in page_title or
                            "just a moment" in page_title.lower() or
                            "cloudflare" in page_content.lower() or
                            "checking your browser" in page_content.lower() or
                            "ray id" in page_content.lower()
                        )
                        
                        if is_cloudflare:
                            if retry < max_cloudflare_retries - 1:
                                wait_time = 10 + (retry * 5)  # Progressive wait: 10s, 15s, 20s
                                print(f"  [{idx}] Cloudflare detected (attempt {retry + 1}/{max_cloudflare_retries}), waiting {wait_time}s...")
                                time.sleep(wait_time)
                                
                                # Try to reload the page
                                try:
                                    event_page.reload(wait_until="domcontentloaded")
                                    time.sleep(5)
                                except:
                                    pass
                            else:
                                print(f"  [{idx}] ✗ Skipped: Cloudflare blocking (max retries reached)")
                                event_page.close()
                                continue
                        else:
                            # Cloudflare cleared, break out of retry loop
                            break
                    
                    # If still blocked after retries, skip this event
                    if is_cloudflare:
                        continue
                    
                    # Wait for content to load properly
                    time.sleep(8)  # Increased wait time for content to fully load
                    
                    # Wait for key elements to appear
                    try:
                        event_page.wait_for_selector("h1", timeout=5000)
                    except:
                        pass
                    
                    # VALIDATION: Check if this is actually an event page
                    h1_elem = event_page.query_selector("h1")
                    if not h1_elem:
                        print(f"  [{idx}] ✗ Skipped: No h1 element found (not an event page)")
                        event_page.close()
                        continue
                    
                    # Extract all required fields
                    event_data = {}
                    
                    # 1. Event Name (using exact XPath provided by user)
                    try:
                        # Use the exact XPath for event name
                        xpath = "//*[@id='online-header-left']/div/div[2]/div[3]/h1"
                        name_elem = event_page.query_selector(f"xpath={xpath}")
                        if name_elem:
                            # Get text content and clean it
                            event_name_text = name_elem.text_content()
                            if event_name_text:
                                event_data["name"] = event_name_text.strip()
                        else:
                            # Fallback: try h1.mb-0
                            name_elem = event_page.query_selector("h1.mb-0")
                            if name_elem:
                                event_data["name"] = name_elem.text_content().strip()
                            else:
                                # Final fallback: any h1
                                h1 = event_page.query_selector("h1")
                                event_data["name"] = h1.text_content().strip() if h1 else "N/A"
                        
                        # VALIDATION: Check if event name looks valid
                        if event_data.get("name"):
                            invalid_names = ["10times.com", "10times", "event", "events", "india"]
                            name_lower = event_data["name"].lower()
                            if any(inv in name_lower for inv in invalid_names) and len(event_data["name"]) < 15:
                                print(f"  [{idx}] ✗ Skipped: Invalid event name '{event_data['name']}'")
                                event_page.close()
                                continue
                    except Exception as e:
                        event_data["name"] = "N/A"
                    
                    # 2. Date & Place
                    try:
                        # Extract date from span with content attribute
                        date_text = "N/A"
                        date_elem = event_page.query_selector("span[content][data-localizer='ignore']")
                        if date_elem:
                            # Get visible date text (e.g., "13 - 15 Nov 2025")
                            date_text = date_elem.text_content().strip() if date_elem.text_content() else "N/A"
                        
                        # Extract venue and city from the location section
                        place = "India"
                        venue_name = ""
                        city_name = ""
                        
                        # Look for city link with class 'bld' (bold)
                        city_link = event_page.query_selector("a.bld.text-decoration-none.text-muted[href*='-in']")
                        if city_link:
                            city_name = city_link.text_content().strip() if city_link.text_content() else ""
                        
                        # Look for venue - find all spans near location section
                        # The venue is typically in a span before the city link
                        if city_link:
                            # Get parent container
                            location_container = city_link.evaluate("el => el.parentElement")
                            # Find all spans in the same container
                            venue_spans = event_page.query_selector_all("a.bld[href*='-in'] ~ span, span ~ a.bld[href*='-in']")
                            
                            # Try to find venue by looking at spans before city link
                            parent_html = event_page.evaluate("""() => {
                                const cityLink = document.querySelector("a.bld.text-decoration-none.text-muted[href*='-in']");
                                if (!cityLink || !cityLink.parentElement) return '';
                                return cityLink.parentElement.innerHTML;
                            }""")
                            
                            if parent_html:
                                # Extract venue from HTML - it's the span before city link
                                import re
                                venue_match = re.search(r'<span[^>]*>([^<]+)</span>', parent_html)
                                if venue_match:
                                    venue_name = venue_match.group(1).strip()
                        
                        # Construct place string
                        if venue_name and city_name:
                            place = f"{venue_name}, {city_name}"
                        elif city_name:
                            place = city_name
                        elif venue_name:
                            place = venue_name
                        else:
                            # Fallback: search for city names in page text
                            page_text = event_page.text_content("body") or ""
                            cities = ["Mumbai", "Delhi", "Bangalore", "Bengaluru", "Chennai", "Kolkata", 
                                     "Hyderabad", "Pune", "Ahmedabad", "Jaipur", "New Delhi", "Gurgaon", 
                                     "Noida", "Goa", "Lucknow", "Chandigarh", "Kochi", "Indore"]
                            
                            for city in cities:
                                if city in page_text:
                                    place = city
                                    break
                        
                        # Combine date and place
                        if date_text != "N/A":
                            event_data["date_place"] = f"{date_text}, {place}"
                        else:
                            event_data["date_place"] = place
                    except Exception as e:
                        event_data["date_place"] = "India"
                    
                    # 3. Website
                    event_data["website"] = event_url
                    
                    # 4. Description
                    try:
                        # Extract description from span#paragraph
                        # Primary: Look for span#paragraph (inside or outside div.mb-2)
                        desc_elem = event_page.query_selector("span#paragraph")
                        if desc_elem:
                            # Use inner_text() instead of text_content() to preserve formatting
                            desc_text = desc_elem.inner_text()
                            if desc_text:
                                # Clean up whitespace but preserve the full text
                                cleaned_desc = ' '.join(desc_text.split())
                                event_data["description"] = cleaned_desc
                            else:
                                # Fallback to text_content if inner_text is empty
                                desc_text = desc_elem.text_content()
                                event_data["description"] = ' '.join(desc_text.split()) if desc_text else "N/A"
                        else:
                            # Fallback: Look for div.mb-2 span#paragraph
                            desc_elem = event_page.query_selector("div.mb-2 span#paragraph")
                            if desc_elem:
                                desc_text = desc_elem.inner_text() or desc_elem.text_content()
                                event_data["description"] = ' '.join(desc_text.split()) if desc_text else "N/A"
                            else:
                                # Last fallback: Other description elements
                                desc_elem = event_page.query_selector(".description, [class*='description']")
                                if desc_elem:
                                    desc_text = desc_elem.inner_text() or desc_elem.text_content()
                                    event_data["description"] = ' '.join(desc_text.split()) if desc_text else "N/A"
                                else:
                                    event_data["description"] = "N/A"
                    except Exception as e:
                        event_data["description"] = "N/A"
                    
                    # 5. Event Type
                    try:
                        page_lower = page_text.lower()
                        if "conference" in page_lower:
                            event_data["event_type"] = "Conference"
                        elif "workshop" in page_lower:
                            event_data["event_type"] = "Workshop"
                        else:
                            event_data["event_type"] = "Trade Show"
                    except:
                        event_data["event_type"] = "Trade Show"
                    
                    # 6. Estimated Turn Out
                    try:
                        # Extract from the table structure with h2 "Estimated Turnout"
                        # Get visitors count and exhibitors count
                        turnout_parts = []
                        
                        # Primary: Look for the visitor count link with specific style
                        visitor_link = event_page.query_selector("a[href*='/visitors'].text-decoration-none[style*='var(--blue)']")
                        if not visitor_link:
                            # Fallback: any visitors link
                            visitor_link = event_page.query_selector("a[href*='/visitors'].text-decoration-none")
                        
                        if visitor_link:
                            visitor_count = visitor_link.text_content().strip() if visitor_link.text_content() else ""
                            # Get the "Visitors" label from div#name_vis
                            visitor_label = event_page.query_selector("div#name_vis")
                            if visitor_label:
                                label_text = visitor_label.text_content().strip() if visitor_label.text_content() else "Visitors"
                                turnout_parts.append(f"{visitor_count} {label_text}")
                            elif visitor_count:
                                turnout_parts.append(f"{visitor_count} Visitors")
                        
                        # Also get exhibitors count with specific style attribute
                        exhibitor_link = event_page.query_selector("a[href*='/exhibitors'].text-decoration-none[style*='var(--blue)']")
                        if not exhibitor_link:
                            # Fallback: any exhibitors link
                            exhibitor_link = event_page.query_selector("a[href*='/exhibitors']")
                        
                        if exhibitor_link:
                            exhibitor_count = exhibitor_link.text_content().strip() if exhibitor_link.text_content() else ""
                            if exhibitor_count:
                                turnout_parts.append(f"{exhibitor_count} Exhibitors")
                        
                        # Combine visitors and exhibitors
                        if turnout_parts:
                            event_data["estimated_turnout"] = ", ".join(turnout_parts)
                        else:
                            # Fallback: Just div#name_vis
                            visitor_elem = event_page.query_selector("div#name_vis")
                            if visitor_elem:
                                visitor_text = visitor_elem.text_content()
                                event_data["estimated_turnout"] = visitor_text.strip() if visitor_text else "N/A"
                            else:
                                event_data["estimated_turnout"] = "N/A"
                    except Exception as e:
                        event_data["estimated_turnout"] = "N/A"
                    
                    # 7. Organizer (using specific selector from memory)
                    try:
                        # Try primary selector
                        org_elem = event_page.query_selector("a#org-name.text-decoration-none")
                        if org_elem:
                            org_text = org_elem.text_content()
                            event_data["organizer"] = org_text.strip() if org_text else "N/A"
                        else:
                            # Try any link with org-name id
                            org_elem = event_page.query_selector("a#org-name")
                            if org_elem:
                                org_text = org_elem.text_content()
                                event_data["organizer"] = org_text.strip() if org_text else "N/A"
                            else:
                                # Try organizer link by href
                                org_elem = event_page.query_selector("a[href*='/organizer/']")
                                if org_elem:
                                    org_text = org_elem.text_content()
                                    event_data["organizer"] = org_text.strip() if org_text else "N/A"
                                else:
                                    event_data["organizer"] = "N/A"
                    except Exception as e:
                        event_data["organizer"] = "N/A"
                    
                    # Only add if event name is valid
                    if event_data["name"] != "N/A" and len(event_data["name"]) > 3:
                        all_events.append(event_data)
                        print(f"  [{idx}] ✓ Scraped: {event_data['name']}")
                        print(f"        - Date & Place: {event_data['date_place']}")
                        print(f"        - Website: {event_data['website']}")
                        print(f"        - Description: {event_data['description'][:100]}..." if len(event_data['description']) > 100 else f"        - Description: {event_data['description']}")
                        print(f"        - Event Type: {event_data['event_type']}")
                        print(f"        - Estimated Turnout: {event_data['estimated_turnout']}")
                        print(f"        - Organizer: {event_data['organizer']}")
                    else:
                        print(f"  [{idx}] ✗ Skipped: Invalid event name ('{event_data['name']}')")  
                        print(f"        URL: {event_url}")
                    
                    # Close event page
                    event_page.close()
                    time.sleep(2)
                    
                except Exception as e:
                    print(f"  [{idx}] ✗ Error: {str(e)[:80]}")
                    try:
                        if 'event_page' in locals():
                            event_page.close()
                    except:
                        pass
                    continue
            
            print(f"\n[6/7] Scraped {len(all_events)} events successfully")
            
            # Close browser
            browser.close()
            
            print("\n[7/7] ✓ Scraping complete!")
            
            return {
                "url": url,
                "events_count": len(all_events),
                "events": all_events,
                "status": "success"
            }
            
        except Exception as e:
            print(f"\n✗ Error during scraping: {e}")
            import traceback
            traceback.print_exc()
            return {
                "url": "https://10times.com/india",
                "error": str(e),
                "status": "error",
                "events": [],
                "events_count": 0
            }

def save_to_json(data: Dict[str, Any], filename: str = "10times.json"):
    """Save scraped data to JSON file"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"✓ Saved to {filename}")

def save_to_csv(events: List[Dict[str, Any]], filename: str = "10times.csv"):
    """Save events to CSV file"""
    if not events:
        print("No events to save to CSV")
        return
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ["name", "date_place", "website", "description", "event_type", "estimated_turnout", "organizer"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(events)
    print(f"✓ Saved to {filename}")

if __name__ == "__main__":
    print("\n" + "="*60)
    print("10TIMES.COM EVENT SCRAPER")
    print("="*60)
    print("\nWorkflow:")
    print("1. Navigate to 10times.com/india")
    print("2. Click 'Business Events' filter")
    print("3. Select 'All' option")
    print("4. Click on each event card title")
    print("5. Scrape 7 fields from detail page")
    print("="*60 + "\n")
    
    # Run scraper in visible mode
    result = scrape_10times_events(headless=False)
    
    # Display summary
    print("\n" + "="*60)
    print("RESULTS SUMMARY")
    print("="*60)
    print(f"Total events scraped: {result.get('events_count', 0)}")
    print(f"Status: {result.get('status', 'unknown')}")
    
    # Show first 5 events
    events = result.get("events", [])
    if events:
        print("\nFirst 5 Events:")
        for i, event in enumerate(events[:5], 1):
            print(f"\n{i}. {event.get('name', 'N/A')}")
            print(f"   Date & Place: {event.get('date_place', 'N/A')}")
            print(f"   Website: {event.get('website', 'N/A')}")
            print(f"   Event Type: {event.get('event_type', 'N/A')}")
            print(f"   Organizer: {event.get('organizer', 'N/A')}")
            print(f"   Estimated Turnout: {event.get('estimated_turnout', 'N/A')}")
    
    # Save results
    print("\n" + "="*60)
    save_to_json(result, "10times.json")
    save_to_csv(events, "10times.csv")
    print("="*60)
    print("\n✓ SCRAPING COMPLETE!")
    print("="*60 + "\n")
