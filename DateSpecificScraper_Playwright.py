import time
from playwright.sync_api import sync_playwright, Page, TimeoutError as PlaywrightTimeoutError
from typing import List, Dict, Any, Optional
import json
import csv
import re

# Define Indian cities to scrape
INDIAN_CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Pune",
    "Ahmedabad", "Jaipur", "Lucknow", "Nagpur", "Indore",]
    
def login_to_10times(page: Page, email: str, password: Optional[str] = None) -> bool:
    """
    Login to 10times.com using the provided email.
    Note: This function assumes you have the password or will handle authentication manually.
    """
    try:
        print("Attempting to log in to 10times.com...")
        page.goto("https://10times.com/login")
        
        # Wait for the page to load
        page.wait_for_selector("#email", timeout=20000)
        
        # Fill in email
        page.fill("#email", email)
        
        # If password is provided, fill it in
        if password:
            page.fill("#password", password)
            
            # Click login button
            page.click("button[type='submit']")
            
            # Wait for login to complete
            time.sleep(5)
        
        # Check if login was successful by looking for account-related elements
        try:
            # If we can find the user's account element, login was successful
            page.wait_for_selector("//*[contains(text(), 'Account') or contains(text(), 'Logout')]", timeout=5000)
            print("Login successful!")
            return True
        except:
            print("Login may require manual intervention or password entry.")
            print("Please complete the login process manually in the browser.")
            input("Press Enter after you've completed the login process...")
            return True
            
    except Exception as e:
        print(f"Error during login: {e}")
        return False

def is_indian_event(event_data: Dict[str, Any]) -> bool:
    """
    Check if an event is an Indian event based on its data
    """
    # Check date_place field for actual Indian locations
    date_place = event_data.get("date_place", "").lower()
    
    # List of Indian cities and locations
    indian_locations = [
        "mumbai", "delhi", "bangalore", "chennai", "kolkata", "hyderabad", "pune",
        "ahmedabad", "jaipur", "surat", "lucknow", "kanpur", "nagpur", "indore",
        "thane", "bhopal", "visakhapatnam", "pimpri-chinchwad", "patna", "vadodara",
        "ghaziabad", "ludhiana", "agra", "nashik", "faridabad", "meerut", "rajkot",
        "kalyan-dombivali", "vasai-virar", "varanasi", "srinagar", "aurangabad",
        "dhanbad", "amritsar", "navi mumbai", "allahabad", "ranchi", "howrah",
        "coimbatore", "jabalpur", "gwalior", "vijayawada", "jodhpur", "madurai",
        "raipur", "kota", "guwahati", "chandigarh", "solapur", "hubli-dharwad",
        "bareilly", "moradabad", "mysore", "gurgaon", "aligarh", "jalandhar",
        "bhubaneswar", "salem", "mira-bhayandar", "warangal", "thiruvananthapuram",
        "bhiwandi", "saharanpur", "guntur", "amravati", "bikaner", "tiruchirappalli",
        "bhilai", "cuttack", "firozabad", "kochi", "noida", "bhavnagar", "dehradun",
        "durgapur", "asansol", "rourkela", "nanded", "kolhapur", "ajmer", "akola",
        "bengaluru"  # Alternative spelling for Bangalore
    ]
    
    # Check if any Indian city is actually mentioned in the date_place
    for location in indian_locations:
        if location in date_place:
            return True
    
    # Also check for "india" but make sure it's not just appended
    if "india" in date_place:
        # Check if it's actually in India or just incorrectly labeled
        non_indian_indicators = ["uae", "dubai", "usa", "netherlands", "egypt", "china", "turkey"]
        for indicator in non_indian_indicators:
            if indicator in date_place:
                return False
        return True
    
    # Check website for Indian domain or location indicators
    website = event_data.get("website", "").lower()
    if "india" in website and ".in" in website:
        return True
    
    # Check description for actual Indian locations
    description = event_data.get("description", "").lower()
    for location in indian_locations:
        if location in description:
            return True
    
    # Check organizer for Indian indicators
    organizer = event_data.get("organizer", "").lower()
    if "india" in organizer:
        return True
    
    return False

def extract_event_page_data(page: Page) -> Dict[str, Any]:
    """
    Extract enriched event data from the event's individual page.
    This function navigates within an already opened event page.
    """
    event_page_data = {}
    
    try:
        # Extract Event Name
        try:
            name_element = page.query_selector("h1.event-title, h1, .event-name")
            event_page_data["name"] = name_element.text_content().strip() if name_element else "N/A"
        except:
            event_page_data["name"] = "N/A"
        
        # Extract Website/Link
        try:
            event_page_data["website"] = page.url
        except:
            event_page_data["website"] = "N/A"
        
        # Extract Description from span#paragraph
        try:
            # First try to get description from span#paragraph
            description_element = page.query_selector("span#paragraph")
            description = description_element.text_content().strip() if description_element else ""
            event_page_data["description"] = description if description else "N/A"
        except:
            # Fallback: Look for about section content
            try:
                about_sections = page.query_selector_all("[class*='about'], .description, [data-testid*='about']")
                description = ""
                for section in about_sections:
                    text = section.text_content().strip() if section else ""
                    if len(text) > 20:
                        description = text[:500]
                        break
                event_page_data["description"] = description if description else "N/A"
            except:
                event_page_data["description"] = "N/A"
        
        # Extract Event Type
        try:
            body_element = page.query_selector("body")
            page_text = body_element.text_content().lower() if body_element else ""
            if "trade" in page_text and "show" in page_text:
                event_page_data["event_type"] = "Trade Show"
            elif "conference" in page_text:
                event_page_data["event_type"] = "Conference"
            elif "workshop" in page_text:
                event_page_data["event_type"] = "Workshop"
            else:
                event_page_data["event_type"] = "Trade Show"
        except:
            event_page_data["event_type"] = "Trade Show"
        
        # Extract Estimated Turnout from visitors link
        try:
            # Look for the visitors link
            turnout_element = page.query_selector("a[href*='/visitors'].text-decoration-none")
            if turnout_element:
                turnout_text = turnout_element.text_content().strip()
                if turnout_text:
                    event_page_data["estimated_turnout"] = turnout_text
                else:
                    event_page_data["estimated_turnout"] = "N/A"
            else:
                event_page_data["estimated_turnout"] = "N/A"
        except:
            event_page_data["estimated_turnout"] = "N/A"
        
        # Extract Organizer from org-name link
        try:
            # Look for the organizer link with id="org-name"
            org_element = page.query_selector("a#org-name.text-decoration-none")
            if org_element:
                org_text = org_element.text_content().strip()
                if org_text and len(org_text) > 2:
                    event_page_data["organizer"] = org_text
                else:
                    event_page_data["organizer"] = "N/A"
            else:
                event_page_data["organizer"] = "N/A"
        except:
            event_page_data["organizer"] = "N/A"
        
        # Extract Date & Place
        try:
            date_element = page.query_selector("[data-start-date][data-end-date], .event-date")
            date_text = ""
            if date_element:
                date_text = date_element.text_content().strip()
            event_page_data["date_place"] = date_text if date_text else "India"
        except:
            event_page_data["date_place"] = "India"
    
    except Exception as e:
        print(f"Error extracting event page data: {e}")
    
    return event_page_data

def scrape_all_india_events(headless: bool = False, max_pages: Optional[int] = None) -> Dict[str, Any]:
    """
    Scrape all events from India page without city filtering
    max_pages=None means scrape all pages until the end
    """
    with sync_playwright() as p:
        try:
            # Launch browser
            print("Launching browser...")
            browser = p.chromium.launch(headless=headless)
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page = context.new_page()
            
            # Navigate to main India page (no city filter)
            url = "https://10times.com/india"
            print(f"Navigating to {url}...")
            page.goto(url, wait_until="domcontentloaded")
            
            # Wait for page to load
            try:
                page.wait_for_load_state("networkidle", timeout=15000)
                print("Page loaded successfully!")
            except PlaywrightTimeoutError:
                print("Page load timeout, but continuing...")
            
            # Wait a bit for the page to fully load
            time.sleep(3)
            
            # Apply Business Events filter
            try:
                print("Applying Business Events filter...")
                
                # Click on the sidebar filter for Business Events
                business_filter_selectors = [
                    "text=Business Events",
                    "a:has-text('Business Events')",
                    "button:has-text('Business Events')",
                    "[data-filter='business']",
                    ".filter-business",
                    "input[type='checkbox'][value*='business']"
                ]
                
                filter_clicked = False
                for selector in business_filter_selectors:
                    try:
                        business_filter = page.query_selector(selector)
                        if business_filter:
                            business_filter.click()
                            print("Clicked Business Events filter")
                            filter_clicked = True
                            time.sleep(2)
                            break
                    except:
                        continue
                
                if not filter_clicked:
                    print("Could not find Business Events filter, continuing without filter...")
                
                # Select "All" option under Business Events if available
                if filter_clicked:
                    try:
                        all_option_selectors = [
                            "text=All",
                            "button:has-text('All')",
                            "a:has-text('All')",
                            "input[type='checkbox'][value='all']",
                            ".select-all"
                        ]
                        
                        for selector in all_option_selectors:
                            try:
                                all_option = page.query_selector(selector)
                                if all_option:
                                    all_option.click()
                                    print("Selected 'All' option under Business Events")
                                    time.sleep(2)
                                    break
                            except:
                                continue
                    except Exception as e:
                        print(f"Could not select 'All' option: {e}")
                
                # Wait for filtered results to load
                time.sleep(3)
                
            except Exception as e:
                print(f"Error applying filters: {e}")
                print("Continuing without filters...")
            
            all_events = []
            page_number = 1
            # No limit on pages - scrape until last page
            
            while True:
                print(f"Scraping page {page_number}...")
                
                # Target actual event cards - not filter elements
                # Look for event cards specifically in the results area, not in filters
                event_cards = page.query_selector_all("div.resultsFirstBoxShadow, div[class*='eventCard'], div[class*='event-card']")
                
                # If no event cards found with those classes, try alternative selectors
                if len(event_cards) == 0:
                    # Look for links to event pages
                    event_links = page.query_selector_all("a[href*='/event/'], a[href*='/expo/']")
                    print(f"Found {len(event_links)} event links on page {page_number}")
                else:
                    print(f"Found {len(event_cards)} event cards on page {page_number}")
                
                events = []
                
                # Process event links instead of date elements
                event_links = page.query_selector_all("a[href*='/event/'], a[href*='/expo/']")
                processed_urls = set()  # Track processed URLs to avoid duplicates
                
                for idx, link in enumerate(event_links):
                    try:
                        website = link.get_attribute("href")
                        print(f"  [DEBUG {idx}] Found link: {website}")
                        if not website or website in processed_urls:
                            print(f"  [SKIP] Already processed or invalid")
                            continue
                        
                        # Skip if it's not a valid event URL
                        if not ("10times.com/" in website and ("/event/" in website or "/expo/" in website)):
                            continue
                        
                        processed_urls.add(website)
                        
                        # Extract event name from link text
                        event_name_text = link.text_content()
                        event_name = event_name_text.strip() if event_name_text else "N/A"
                        
                        # Skip if name is too short or looks like filter text
                        if not event_name or len(event_name) < 3:
                            continue
                        if "filter" in event_name.lower() or "save" in event_name.lower():
                            continue
                        
                        # Try to find location near this link
                        location = "India"
                        try:
                            # Get parent container
                            parent = link.evaluate_handle("el => el.closest('div')")
                            if parent:
                                location_text = page.evaluate("el => el.textContent", parent)
                                # Extract city names if present
                                for city in ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Pune"]:
                                    if city in location_text:
                                        location = city
                                        break
                        except:
                            pass
                        
                        # Navigate to event page for enriched data
                        organizer = "N/A"
                        estimated_turnout = "N/A"
                        event_page_description = "N/A"
                        event_page_type = "Trade Show"
                        
                        if event_name != "N/A" and website != "N/A" and website.startswith("http"):
                            event_page = None
                            try:
                                print(f"  [NAVIGATE] To event page: {event_name[:50]}")
                                
                                # Open new page for event details
                                event_page = context.new_page()
                                event_page.goto(website, wait_until="domcontentloaded")
                                event_page.wait_for_load_state("networkidle", timeout=5000)
                                
                                # Extract enriched data
                                event_page_data = extract_event_page_data(event_page)
                                
                                organizer = event_page_data.get("organizer", "N/A")
                                estimated_turnout = event_page_data.get("estimated_turnout", "N/A")
                                event_page_description = event_page_data.get("description", "N/A")
                                event_page_type = event_page_data.get("event_type", "Trade Show")
                                
                                # Close event page
                                event_page.close()
                                time.sleep(1)
                                
                            except Exception as nav_error:
                                print(f"  [ERROR] Navigation failed: {str(nav_error)[:80]}")
                                try:
                                    if event_page:
                                        event_page.close()
                                except:
                                    pass
                        
                        # Extract description from container
                        description = event_page_description if event_page_description != "N/A" else "N/A"
                        try:
                            if description == "N/A":
                                container_text = container_locator.text_content().strip()
                                if container_text:
                                    description = container_text[:500] + "..." if len(container_text) > 500 else container_text
                        except:
                            pass
                        
                        # Extract event type
                        event_type = event_page_type
                        
                        # Create properly formatted date_place field
                        date_place = f"{location}"
                        
                        # Create event data
                        event_data = {
                            "name": event_name or "N/A",
                            "date_place": date_place,
                            "website": website or "N/A",
                            "description": description or "N/A",
                            "event_type": event_type,
                            "estimated_turnout": estimated_turnout,
                            "organizer": organizer
                        }
                        
                        # Only add events with meaningful names
                        if event_data["name"] != "N/A" and len(event_data["name"]) > 2:
                            # Don't filter by Indian location - add all events
                            is_duplicate = False
                            for existing_event in events:
                                if existing_event["name"] == event_data["name"]:
                                    is_duplicate = True
                                    break
                            
                            if not is_duplicate:
                                events.append(event_data)
                                print(f"Extracted: {event_name} - {date_place}")
                        else:
                            print(f"Skipping event with invalid name: {event_name}")
                        
                    except Exception as e:
                        print(f"Error processing event link {idx}: {e}")
                        continue
                
                # Add events from this page
                all_events.extend(events)
                print(f"Extracted {len(events)} events from page {page_number}")
                
                # Look for next page button
                try:
                    # Check if there's a next page button and if it's enabled
                    next_button = page.query_selector("a:has-text('Next'), a[rel='next'], .pagination a:not(.disabled)")
                    
                    if next_button:
                        # Check if the next button is disabled or at the end
                        is_disabled = next_button.get_attribute("class")
                        if is_disabled and "disabled" in is_disabled:
                            print("Reached last page (Next button disabled)")
                            break
                        
                        print(f"Clicking next page...")
                        next_button.click()
                        page.wait_for_load_state("networkidle", timeout=5000)
                        time.sleep(3)
                        page_number += 1
                    else:
                        print("No next page button found - reached last page")
                        break
                except Exception as e:
                    print(f"No more pages found: {e}")
                    break
            
            print(f"Successfully extracted {len(all_events)} events from {page_number} pages")
            
            browser.close()
            
            return {
                "url": url,
                "events_count": len(all_events),
                "events": all_events,
                "pages_scraped": page_number,
                "status": "success"
            }
            
        except Exception as e:
            print(f"Error during scraping: {e}")
            return {
                "url": "https://10times.com/india",
                "error": str(e),
                "status": "error"
            }

def scrape_events_for_city(city: str, headless: bool = True, max_pages: int = 6) -> Dict[str, Any]:
    """
    Scrape all events for a specific city using Playwright
    """
    with sync_playwright() as p:
        try:
            # Launch browser
            print(f"[{city}] Launching browser...")
            browser = p.chromium.launch(headless=headless)
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page = context.new_page()
            
            # Construct URL for the specific city
            url = f"https://10times.com/india?location={city.replace(' ', '%20')}"
            print(f"[{city}] Navigating to {url}...")
            page.goto(url, wait_until="domcontentloaded")
            
            # Wait for page to load
            try:
                page.wait_for_load_state("networkidle", timeout=15000)
                print(f"[{city}] Page loaded successfully!")
            except PlaywrightTimeoutError:
                print(f"[{city}] Page load timeout, but continuing...")
            
            # Wait a bit for the page to fully load
            time.sleep(3)
            
            # Apply Business Events filter
            try:
                print(f"[{city}] Applying Business Events filter...")
                
                # Click on the sidebar filter for Business Events
                # Try multiple possible selectors for the Business Events filter
                business_filter_selectors = [
                    "text=Business Events",
                    "a:has-text('Business Events')",
                    "button:has-text('Business Events')",
                    "[data-filter='business']",
                    ".filter-business",
                    "input[type='checkbox'][value*='business']"
                ]
                
                filter_clicked = False
                for selector in business_filter_selectors:
                    try:
                        business_filter = page.query_selector(selector)
                        if business_filter:
                            business_filter.click()
                            print(f"[{city}] Clicked Business Events filter")
                            filter_clicked = True
                            time.sleep(2)
                            break
                    except:
                        continue
                
                if not filter_clicked:
                    print(f"[{city}] Could not find Business Events filter, continuing without filter...")
                
                # Select "All" option under Business Events if available
                if filter_clicked:
                    try:
                        all_option_selectors = [
                            "text=All",
                            "button:has-text('All')",
                            "a:has-text('All')",
                            "input[type='checkbox'][value='all']",
                            ".select-all"
                        ]
                        
                        for selector in all_option_selectors:
                            try:
                                all_option = page.query_selector(selector)
                                if all_option:
                                    all_option.click()
                                    print(f"[{city}] Selected 'All' option under Business Events")
                                    time.sleep(2)
                                    break
                            except:
                                continue
                    except Exception as e:
                        print(f"[{city}] Could not select 'All' option: {e}")
                
                # Wait for filtered results to load
                time.sleep(3)
                
            except Exception as e:
                print(f"[{city}] Error applying filters: {e}")
                print(f"[{city}] Continuing without filters...")
            
            all_events = []
            page_number = 1
            max_pages = min(max_pages, 6)
            
            while page_number <= max_pages:
                print(f"[{city}] Scraping page {page_number}...")
                
                # Target date elements with data attributes
                date_elements = page.query_selector_all(".small.fw-500[data-start-date][data-end-date], [data-start-date][data-end-date]")
                
                print(f"[{city}] Found {len(date_elements)} date elements on page {page_number}")
                
                events = []
                for i, date_element in enumerate(date_elements):
                    try:
                        # Get date attributes
                        start_date = date_element.get_attribute("data-start-date")
                        end_date = date_element.get_attribute("data-end-date")
                        
                        # Find parent event container
                        event_container = date_element.evaluate("element => { \
                            let parent = element; \
                            for (let i = 0; i < 5; i++) { \
                                parent = parent.parentElement; \
                                if (!parent) break; \
                                const hasHeading = parent.querySelector('h1, h2, h3, h4'); \
                                const hasEventLink = parent.querySelector('a[href*=\"event\"], a[href*=\"expo\"]'); \
                                const className = parent.className || ''; \
                                if (hasHeading || hasEventLink || className.includes('box')) { \
                                    return parent; \
                                } \
                            } \
                            return element.parentElement; \
                        }")
                        
                        # Use locator for the container
                        container_locator = page.locator(f"xpath=//div[contains(@class, 'box')]").nth(i)
                        
                        # Extract event name
                        event_name = "N/A"
                        try:
                            heading = container_locator.locator("h1, h2, h3, h4").first
                            if heading.count() > 0:
                                event_name = heading.text_content().strip()
                        except:
                            try:
                                links = container_locator.locator("a").all()
                                for link in links:
                                    href = link.get_attribute("href") or ""
                                    text = link.text_content().strip()
                                    if href and ("event" in href or "expo" in href) and text:
                                        event_name = text
                                        break
                                    elif text and len(text) > 3:
                                        event_name = text
                            except:
                                pass
                        
                        # Extract location
                        location = city
                        try:
                            location_elem = container_locator.locator(".location, .city, .venue, [class*='location'], [class*='city']").first
                            if location_elem.count() > 0:
                                extracted_location = location_elem.text_content().strip()
                                if extracted_location:
                                    location = extracted_location
                        except:
                            pass
                        
                        # Extract website
                        website = "N/A"
                        try:
                            links = container_locator.locator("a").all()
                            for link in links:
                                href = link.get_attribute("href") or ""
                                if href:
                                    if "10times.com" in href and ("/event/" in href or "/expo/" in href or "/exhibition/" in href):
                                        website = href
                                        break
                                    elif "10times.com" in href and website == "N/A":
                                        website = href
                                    elif href.startswith("http") and website == "N/A":
                                        website = href
                        except:
                            pass
                        
                        # Navigate to event page for enriched data
                        organizer = "N/A"
                        estimated_turnout = "N/A"
                        event_page_description = "N/A"
                        event_page_type = "Trade Show"
                        
                        if event_name != "N/A" and website != "N/A" and website.startswith("http"):
                            event_page = None
                            try:
                                print(f"[{city}]   [NAVIGATE] To event page: {event_name[:50]}")
                                
                                # Open new page for event details
                                event_page = context.new_page()
                                event_page.goto(website, wait_until="domcontentloaded")
                                event_page.wait_for_load_state("networkidle", timeout=5000)
                                
                                # Extract enriched data
                                event_page_data = extract_event_page_data(event_page)
                                
                                organizer = event_page_data.get("organizer", "N/A")
                                estimated_turnout = event_page_data.get("estimated_turnout", "N/A")
                                event_page_description = event_page_data.get("description", "N/A")
                                event_page_type = event_page_data.get("event_type", "Trade Show")
                                
                                # Close event page
                                event_page.close()
                                time.sleep(1)
                                
                            except Exception as nav_error:
                                print(f"[{city}]   [ERROR] Navigation failed: {str(nav_error)[:80]}")
                                try:
                                    if event_page:
                                        event_page.close()
                                except:
                                    pass
                        
                        # Extract description from container
                        description = event_page_description if event_page_description != "N/A" else "N/A"
                        try:
                            if description == "N/A":
                                container_text = container_locator.text_content().strip()
                                if container_text:
                                    description = container_text[:500] + "..." if len(container_text) > 500 else container_text
                        except:
                            pass
                        
                        # Extract event type
                        event_type = event_page_type
                        
                        # Create properly formatted date_place field
                        actual_location = location if location != "N/A" else city
                        date_place = f"{actual_location}"
                        
                        # Create event data
                        event_data = {
                            "name": event_name or "N/A",
                            "date_place": date_place,
                            "website": website or "N/A",
                            "description": description or "N/A",
                            "event_type": event_type,
                            "estimated_turnout": estimated_turnout,
                            "organizer": organizer
                        }
                        
                        # Only add events with meaningful names
                        if event_data["name"] != "N/A" and len(event_data["name"]) > 2:
                            if is_indian_event(event_data):
                                is_duplicate = False
                                for existing_event in events:
                                    if existing_event["name"] == event_data["name"]:
                                        is_duplicate = True
                                        break
                                
                                if not is_duplicate:
                                    events.append(event_data)
                                    print(f"[{city}] Extracted: {event_name} - {date_place}")
                            else:
                                print(f"[{city}] Skipping non-Indian event: {event_name}")
                        
                    except Exception as e:
                        print(f"[{city}] Error processing element {i}: {e}")
                        continue
                
                # Add events from this page
                all_events.extend(events)
                print(f"[{city}] Extracted {len(events)} events from page {page_number}")
                
                # Look for next page button
                try:
                    next_button = page.query_selector("a:has-text('Next'), a[rel='next'], .pagination a")
                    if next_button and page_number < max_pages:
                        print(f"[{city}] Clicking next page...")
                        next_button.click()
                        page.wait_for_load_state("networkidle", timeout=5000)
                        time.sleep(3)
                        page_number += 1
                    else:
                        break
                except:
                    print(f"[{city}] No more pages found")
                    break
            
            print(f"[{city}] Successfully extracted {len(all_events)} events from {page_number} pages")
            
            browser.close()
            
            return {
                "city": city,
                "url": url,
                "events_count": len(all_events),
                "events": all_events,
                "pages_scraped": page_number,
                "status": "success"
            }
            
        except Exception as e:
            print(f"[{city}] Error during scraping: {e}")
            return {
                "city": city,
                "url": f"https://10times.com/india?location={city.replace(' ', '%20')}",
                "error": str(e),
                "status": "error"
            }

def scrape_multiple_cities(cities: List[str], headless: bool = True, max_pages: int = 6) -> Dict[str, Any]:
    """
    Scrape events for multiple cities and combine results
    """
    print("Starting multi-city event scraping...")
    all_results = {}
    combined_events = []
    
    for city in cities:
        try:
            print(f"\n{'='*60}")
            print(f"Processing {city}")
            print(f"{'='*60}")
            
            result = scrape_events_for_city(city, headless, max_pages)
            all_results[city] = result
            
            # Add events to combined list
            if result.get("status") == "success":
                combined_events.extend(result.get("events", []))
                print(f"[{city}] Added {result.get('events_count', 0)} events to combined results")
            else:
                print(f"[{city}] Failed to scrape: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"Error scraping {city}: {e}")
            all_results[city] = {
                "city": city,
                "error": str(e),
                "status": "error"
            }
    
    # Return combined results
    return {
        "cities_processed": len(cities),
        "total_events": len(combined_events),
        "results": all_results,
        "combined_events": combined_events,
        "status": "completed"
    }

def save_events_to_json(result: Dict[str, Any], filename: str = "multi_city_events.json"):
    """
    Save events data to JSON file
    """
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"Events data saved to {filename}")
    except Exception as e:
        print(f"Error saving to JSON: {e}")

def save_events_to_csv(events: List[Dict[str, Any]], filename: str = "multi_city_events.csv"):
    """
    Save events data to CSV file
    """
    try:
        if not events:
            print("No events to save to CSV")
            return
            
        fieldnames = [
            "name",
            "date_place", 
            "website",
            "description",
            "event_type",
            "estimated_turnout",
            "organizer"
        ]
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for event in events:
                filtered_event = {key: event.get(key, "N/A") for key in fieldnames}
                writer.writerow(filtered_event)
        
        print(f"Events saved to {filename}")
    except Exception as e:
        print(f"Error saving to CSV: {e}")

if __name__ == "__main__":
    print("Multi-City Event Scraper for 10times.com (Playwright Version)")
    print("=" * 50)
    
    print(f"Scraping all events from India (no city filtering)...")
    print(f"Will scrape ALL pages until the end.")
    
    # Run in visible mode (headless=False) and scrape all pages
    result = scrape_all_india_events(headless=False, max_pages=None)
    
    # Display summary
    print("\n" + "=" * 60)
    print("SCRAPING RESULTS SUMMARY")
    print("=" * 60)
    
    print(f"Total events found: {result.get('events_count', 0)}")
    
    # Show first 10 events
    print("\nFirst 10 Events:")
    for i, event in enumerate(result.get("events", [])[:10], 1):
        print(f"\n{i}. {event.get('name', 'N/A')}")
        print(f"   Date & Place: {event.get('date_place', 'N/A')}")
        print(f"   Website: {event.get('website', 'N/A')}")
        print(f"   Organizer: {event.get('organizer', 'N/A')}")
        print(f"   Estimated Turnout: {event.get('estimated_turnout', 'N/A')}")
    
    # Save results
    save_events_to_json(result, "10times.json")
    save_events_to_csv(result.get("events", []), "10times.csv")
    
    print(f"\n✓ Data saved to: 10times.json")
    print(f"✓ CSV saved to: 10times.csv")
