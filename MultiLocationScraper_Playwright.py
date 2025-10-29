import time
from playwright.sync_api import sync_playwright, Page, TimeoutError as PlaywrightTimeoutError
from typing import List, Dict, Any
import json
import csv
import re

# Define locations to scrape - expanded list of Indian cities
LOCATIONS = [
    "Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Pune",
    "Ahmedabad", "Jaipur", "Surat", "Lucknow", "Kanpur", "Nagpur", "Indore",
    "Thane", "Bhopal", "Visakhapatnam", "Pimpri-Chinchwad", "Patna", "Vadodara",
    "Ghaziabad", "Ludhiana", "Agra", "Nashik", "Faridabad", "Meerut", "Rajkot",
    "Kalyan-Dombivali", "Vasai-Virar", "Varanasi", "Srinagar", "Aurangabad",
    "Dhanbad", "Amritsar", "Navi Mumbai", "Allahabad", "Ranchi", "Howrah",
    "Coimbatore", "Jabalpur", "Gwalior", "Vijayawada", "Jodhpur", "Madurai",
    "Raipur", "Kota", "Guwahati", "Chandigarh", "Solapur", "Hubli-Dharwad",
    "Bareilly", "Moradabad", "Mysore", "Gurgaon", "Aligarh", "Jalandhar",
    "Bhubaneswar", "Salem", "Mira-Bhayandar", "Warangal", "Thiruvananthapuram",
    "Bhiwandi", "Saharanpur", "Guntur", "Amravati", "Bikaner", "Tiruchirappalli",
    "Bhilai", "Cuttack", "Firozabad", "Kochi", "Noida", "Bhavnagar", "Dehradun",
    "Durgapur", "Asansol", "Rourkela", "Nanded", "Kolhapur", "Ajmer", "Akola"
]

# Remove duplicates while preserving order
LOCATIONS = list(dict.fromkeys(LOCATIONS))

def extract_event_page_data(page: Page) -> Dict[str, Any]:
    """
    Extract enriched event data from the event's individual page.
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
            description_element = page.query_selector("span#paragraph")
            description = description_element.text_content().strip() if description_element else ""
            event_page_data["description"] = description if description else "N/A"
        except:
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
        
        # Extract Estimated Turnout
        try:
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
        
        # Extract Organizer
        try:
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

def extract_event_details(page: Page, event_box, context, location: str = "") -> Dict[str, Any]:
    """
    Extract detailed information from an event element
    """
    event_data = {}
    
    try:
        # Extract event name
        event_name = "N/A"
        event_link = "N/A"
        
        try:
            link_element = event_box.query_selector("a[href*='/event'], a[href*='/expo']")
            if link_element:
                event_name = link_element.text_content().strip()
                event_link = link_element.get_attribute("href")
            else:
                name_element = event_box.query_selector("h1, h2, h3, h4")
                if name_element:
                    event_name = name_element.text_content().strip()
        except:
            pass
        
        event_data["name"] = event_name
        
        # Extract date and place
        try:
            date_element = event_box.query_selector("[data-start-date][data-end-date]")
            date_text = ""
            location_text = ""
            
            if date_element:
                formatted_date = date_element.text_content().strip()
                if formatted_date:
                    date_text = formatted_date
            
            location_elem = event_box.query_selector(".location, .city, .venue, [class*='location'], [class*='city']")
            if location_elem:
                location_text = location_elem.text_content().strip()
            
            if date_text and location_text:
                event_data["date_place"] = f"{date_text}, {location_text}, India"
            elif date_text:
                event_data["date_place"] = f"{date_text}, India"
            elif location_text:
                event_data["date_place"] = f"{location_text}, India"
            else:
                event_data["date_place"] = "India"
        except:
            event_data["date_place"] = "India"
        
        # Extract website
        website = "N/A"
        if event_link and event_link.startswith("http"):
            website = event_link
        else:
            try:
                links = event_box.query_selector_all("a")
                for link in links:
                    href = link.get_attribute("href")
                    if href and href.startswith("http"):
                        link_text = link.text_content().lower()
                        if any(keyword in link_text for keyword in ["website", "register", "official"]):
                            website = href
                            break
                        elif website == "N/A":
                            website = href
            except:
                pass
        
        event_data["website"] = website
        
        # Navigate to event page for enriched data
        organizer = "N/A"
        estimated_turnout = "N/A"
        description = "N/A"
        event_type = "Trade Show"
        
        if event_name != "N/A" and website != "N/A" and website.startswith("http"):
            event_page = None
            try:
                print(f"  [INFO] Navigating to: {event_name}")
                
                event_page = context.new_page()
                event_page.goto(website, wait_until="domcontentloaded")
                event_page.wait_for_load_state("networkidle", timeout=5000)
                
                event_page_data = extract_event_page_data(event_page)
                
                organizer = event_page_data.get("organizer", "N/A")
                estimated_turnout = event_page_data.get("estimated_turnout", "N/A")
                description = event_page_data.get("description", "N/A")
                event_type = event_page_data.get("event_type", "Trade Show")
                
                event_page.close()
                time.sleep(1)
                
            except Exception as e:
                print(f"  [ERROR] Error navigating: {str(e)[:60]}")
                try:
                    if event_page:
                        event_page.close()
                except:
                    pass
        
        # Fallback description from box
        if description == "N/A":
            try:
                element_text = event_box.text_content()
                lines = element_text.split('\n')
                description_lines = [line.strip() for line in lines 
                                   if len(line.strip()) > 20 and 
                                   not any(keyword in line.lower() for keyword in 
                                   ["india", "date", "time", "location", "venue"])]
                
                if description_lines:
                    description = max(description_lines, key=len)
                else:
                    description = element_text[:200].strip() if len(element_text) > 10 else "N/A"
            except:
                pass
        
        event_data["description"] = description
        event_data["event_type"] = event_type
        event_data["estimated_turnout"] = estimated_turnout
        event_data["organizer"] = organizer
            
    except Exception as e:
        print(f"Error extracting event details: {e}")
        event_data = {
            "name": "N/A",
            "date_place": "India",
            "website": "N/A",
            "description": "N/A",
            "event_type": "Trade Show",
            "estimated_turnout": "N/A",
            "organizer": "N/A"
        }
    
    return event_data

def scrape_location_events(location: str, headless: bool = True) -> Dict[str, Any]:
    """
    Scrape events for a specific location using Playwright
    """
    with sync_playwright() as p:
        try:
            print(f"Scraping {location}...")
            
            browser = p.chromium.launch(headless=headless)
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )
            page = context.new_page()
            
            # Navigate to location URL
            url = f"https://10times.com/india?location={location}"
            page.goto(url, wait_until="domcontentloaded")
            
            # Wait for page load
            try:
                page.wait_for_load_state("networkidle", timeout=20000)
            except PlaywrightTimeoutError:
                pass
            
            time.sleep(3)
            
            # Find event elements
            event_boxes = page.query_selector_all("div.box")
            
            # Filter to elements with date data
            actual_events = []
            for box in event_boxes:
                try:
                    date_elem = box.query_selector("[data-start-date][data-end-date]")
                    if date_elem:
                        actual_events.append(box)
                except:
                    pass
            
            print(f"Found {len(event_boxes)} boxes, {len(actual_events)} are events in {location}")
            
            # Extract event data
            events = []
            for i, event_box in enumerate(actual_events[:15]):  # Limit to 15
                try:
                    event_data = extract_event_details(page, event_box, context, location)
                    if event_data.get("name") != "N/A":
                        events.append(event_data)
                        print(f"  [{i+1}] Extracted: {event_data['name'][:50]}")
                except Exception as e:
                    print(f"  [Error {i+1}]: {str(e)[:60]}")
                    continue
            
            browser.close()
            
            return {
                "location": location,
                "events_count": len(events),
                "events": events
            }
            
        except Exception as e:
            print(f"Error scraping {location}: {e}")
            return {"location": location, "error": str(e)}

def scrape_all_locations(headless: bool = True) -> Dict[str, Any]:
    """
    Scrape events for all predefined locations
    """
    print("Starting multi-location event scraping...")
    results = {}
    
    for location in LOCATIONS:
        try:
            result = scrape_location_events(location, headless)
            results[location] = result
            print(f"Completed {location}: {result.get('events_count', 0)} events")
            time.sleep(2)
        except Exception as e:
            print(f"Failed to scrape {location}: {e}")
            results[location] = {"location": location, "error": str(e)}
    
    return results

def save_results_to_json(results: Dict[str, Any], filename: str = "all_events_playwright.json"):
    """
    Save results to JSON file
    """
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"Results saved to {filename}")
    except Exception as e:
        print(f"Error saving to JSON: {e}")

def save_results_to_csv(results: Dict[str, Any], filename: str = "all_events_playwright.csv"):
    """
    Save results to CSV file
    """
    try:
        fieldnames = [
            "location",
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
            
            for location, data in results.items():
                events = data.get("events", [])
                if events:
                    for event in events:
                        row = {"location": location}
                        for key in fieldnames[1:]:
                            row[key] = event.get(key, "N/A")
                        writer.writerow(row)
                else:
                    writer.writerow({
                        "location": location,
                        "name": "No events found",
                        "date_place": "N/A",
                        "website": "N/A",
                        "description": "N/A",
                        "event_type": "N/A",
                        "estimated_turnout": "N/A",
                        "organizer": "N/A"
                    })
        
        print(f"Results saved to {filename}")
    except Exception as e:
        print(f"Error saving to CSV: {e}")

if __name__ == "__main__":
    print("Multi-Location Event Scraper for 10times.com (Playwright Version)")
    print("=" * 50)
    
    # Scrape all locations in visible mode (headless=False)
    results = scrape_all_locations(headless=False)
    
    # Display summary
    print("\n" + "=" * 50)
    print("SCRAPING SUMMARY")
    print("=" * 50)
    
    total_events = 0
    for location, data in results.items():
        event_count = data.get("events_count", 0)
        total_events += event_count
        print(f"{location}: {event_count} events")
    
    print(f"\nTotal Events: {total_events}")
    
    # Save to files
    save_results_to_json(results, "10times_playwright.json")
    save_results_to_csv(results, "all_locations_events_playwright.csv")
    
    print("\nSample event data:")
    for location, data in list(results.items())[:2]:
        events = data.get("events", [])
        if events:
            event = events[0]
            print(f"\n{location} - {event['name']}")
            print(f"  Date & Place: {event.get('date_place', 'N/A')}")
            print(f"  Website: {event.get('website', 'N/A')}")
            print(f"  Event Type: {event.get('event_type', 'N/A')}")
            print(f"  Organizer: {event.get('organizer', 'N/A')}")
    
    print(f"\n✓ Main data saved to: 10times_playwright.json")
    print(f"✓ CSV data saved to: all_locations_events_playwright.csv")
