import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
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
    "Durgapur", "Asansol", "Rourkela", "Nanded", "Kolhapur", "Ajmer", "Akola",
    "Gulbarga", "Jamshedpur", "Ujjain", "Loni", "Siliguri", "Jhansi", "Ulhasnagar",
    "Nellore", "Jammu", "Sangli-Miraj", "Belgaum", "Ambattur", "Tirunelveli",
    "Malegaon", "Gaya", "Jalgaon", "Udaipur", "Maheshtala", "Tiruppur", "Davanagere",
    "Kozhikode", "Akbarpur", "Kurnool", "Bokaro Steel City", "Rajpur Sonarpur",
    "Ballari", "Aurangabad", "Muzaffarnagar", "Kavali", "Raichur", "Bhusawal",
    "Ozhukarai", "Bidar", "Parbhani", "Panihati", "Latur", "Korba", "Machilipatnam",
    "Raiganj", "Chandrapur", "Junagadh", "Porbandar", "Rajahmundry", "Shahjahanpur",
    "Thrissur", "Alwar", "Bardhaman", "Kulti", "Nizamabad", "Purnia", "Morena",
    "Siwan", "Bharatpur", "Satna", "Begusarai", "Sonipat", "Hapur", "Sikar",
    "Gandhidham", "Bhind", "Mandya", "Mirzapur", "Guna", "Etawah", "Sambhal",
    "Shivpuri", "Rewa", "Kannur", "Malkajgiri", "Bettiah", "Pollachi", "Buxar",
    "Suryapet", "Jamnagar", "Sitapur", "Mathura", "Sirsa", "Kishanganj", "Pathanamthitta",
    "Haridwar", "Sangamner", "Pune", "Bally", "Nagarkurnool", "Bongaigaon", "Bidhannagar",
    "Bilaspur", "Aizawl", "Ambala", "Bulandshahr", "Karimnagar", "Rohtak", "Sri Ganganagar",
    "Bikaner", "Arrah", "Erode", "Naihati", "Bhatpara", "Raichur", "Ramagundam", "Rajapalayam",
    "Silchar", "Nadiad", "Sambalpur", "Shimla", "Thanjavur", "Katni", "Karnal", "Rajnandgaon",
    "Muzaffarpur", "Patiala", "Nalgonda", "Shahjahanpur", "Rourkela", "Gandhinagar", "Palakkad",
    "Bally", "Nagercoil", "Bharuch", "Karaikudi", "Kishanganj", "Jamalpur", "Sikar", "Kakinada",
    "Rajpur Sonarpur", "Bokaro Steel City", "South Dumdum", "Tirupati", "Gangtok", "Amroha",
    "Bahraich", "Bally", "Raiganj", "Siliguri", "Rajahmundry", "Bharatpur", "Raipur", "Sambalpur",
    "Munger", "Panchkula", "Raichur", "Parbhani", "Nadiad", "Darbhanga", "Bettiah", "Sikar",
    "Karaikudi", "Bhind", "Nagercoil", "Shimla", "Kakinada", "Buxar", "Aizawl", "Gangtok"
]

# Remove duplicates while preserving order
LOCATIONS = list(dict.fromkeys(LOCATIONS))

def extract_event_page_data(driver) -> Dict[str, Any]:
    """
    Extract enriched event data from the event's individual page.
    This function navigates within an already opened event page.
    """
    event_page_data = {}
    
    try:
        # Extract Event Name
        try:
            name_element = driver.find_element(By.CSS_SELECTOR, "h1.event-title, h1, .event-name")
            event_page_data["name"] = name_element.text.strip()
        except:
            event_page_data["name"] = "N/A"
        
        # Extract Website/Link
        try:
            event_page_data["website"] = driver.current_url
        except:
            event_page_data["website"] = "N/A"
        
        # Extract Description from span#paragraph
        try:
            # First try to get description from span#paragraph
            description_element = driver.find_element(By.CSS_SELECTOR, "span#paragraph")
            description = description_element.text.strip()
            event_page_data["description"] = description if description else "N/A"
        except:
            # Fallback: Look for about section content
            try:
                about_sections = driver.find_elements(By.CSS_SELECTOR, "[class*='about'], .description, [data-testid*='about']")
                description = ""
                for section in about_sections:
                    text = section.text.strip()
                    if len(text) > 20:
                        description = text[:500]
                        break
                event_page_data["description"] = description if description else "N/A"
            except:
                event_page_data["description"] = "N/A"
        
        # Extract Event Type
        try:
            page_text = driver.find_element(By.TAG_NAME, "body").text.lower()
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
            # Look for the visitors link: a[href*='/visitors'][class*='text-decoration-none']
            turnout_elements = driver.find_elements(By.CSS_SELECTOR, "a[href*='/visitors'].text-decoration-none")
            if turnout_elements:
                turnout_text = turnout_elements[0].text.strip()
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
            org_elements = driver.find_elements(By.CSS_SELECTOR, "a#org-name.text-decoration-none")
            if org_elements:
                org_text = org_elements[0].text.strip()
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
            date_elements = driver.find_elements(By.CSS_SELECTOR, "[data-start-date][data-end-date], .event-date")
            date_text = ""
            if date_elements:
                date_text = date_elements[0].text.strip()
            event_page_data["date_place"] = date_text if date_text else "India"
        except:
            event_page_data["date_place"] = "India"
    
    except Exception as e:
        print(f"Error extracting event page data: {e}")
    
    return event_page_data

def extract_event_details(driver, event_element, location: str = "") -> Dict[str, Any]:
    """
    Extract detailed information from an event element by clicking on it
    and navigating to the event page for enriched data.
    
    Required Fields:
    - Event Name 
    - Date & Place 
    - Website 
    - Description 
    - Event Type
    - Estimated Turn Out 
    - Organizer
    """
    event_data = {}
    
    main_window = driver.current_window_handle
    event_page_data = {}
    
    try:
        # First, extract event name and link from the event card
        event_name = "N/A"
        event_link = "N/A"
        
        try:
            # Look for the clickable link element
            link_element = event_element.find_element(By.CSS_SELECTOR, "a[href*='/event'], a[href*='/expo'], a")
            event_name = link_element.text.strip()
            event_link = link_element.get_attribute("href")
            
            # If event link is not found or doesn't have proper URL format, try parent elements
            if not event_link or not event_link.startswith("http"):
                event_link = "N/A"
        except:
            try:
                # Fallback: try to get heading element
                name_element = event_element.find_element(By.CSS_SELECTOR, "h1, h2, h3, h4")
                event_name = name_element.text.strip()
            except:
                pass
        
        # If we found a valid event link, click on it and navigate to the event page
        if event_name != "N/A" and event_link != "N/A":
            try:
                print(f"  [INFO] Clicking on event: {event_name}")
                print(f"  [INFO] Event link: {event_link}")
                
                # Store current window handle
                main_window = driver.current_window_handle
                
                # Open event page in new tab
                driver.execute_script("window.open('');")
                driver.switch_to.window(driver.window_handles[1])
                
                # Navigate to the event page
                driver.get(event_link)
                time.sleep(2)  # Wait for page to load
                
                # Extract enriched data from the event page
                event_page_data = extract_event_page_data(driver)
                
                # Close the event page tab and switch back to main page
                driver.close()
                driver.switch_to.window(main_window)
                time.sleep(1)  # Brief pause before processing next event
                
            except Exception as nav_error:
                print(f"  [ERROR] Error navigating to event page: {nav_error}")
                # Make sure we're back on the main page
                try:
                    window_handles = driver.window_handles
                    if window_handles:
                        driver.switch_to.window(window_handles[0])
                except:
                    pass
        
        # Use extracted page data if available, otherwise extract from card
        if event_page_data:
            event_data = event_page_data
            if "name" not in event_data or event_data["name"] == "N/A":
                event_data["name"] = event_name
        else:
            # Fallback to card data extraction
            event_data["name"] = event_name
        
        # Extract Date & Place (combined field) - Using your specific inspect code approach
        try:
            # Look for date elements with the specific attributes you provided
            date_elements = event_element.find_elements(By.CSS_SELECTOR, 
                ".small.fw-500[data-start-date][data-end-date], [data-start-date][data-end-date]")
            
            date_text = ""
            location_text = ""
            
            if date_elements:
                date_element = date_elements[0]
                start_date = date_element.get_attribute("data-start-date")
                end_date = date_element.get_attribute("data-end-date")
                # Get the visible text which contains the formatted date
                formatted_date = date_element.text.strip()
                
                # Use the formatted date from the element text as it's more readable
                if formatted_date:
                    date_text = formatted_date
                elif start_date:
                    # Fallback to the data attribute if no text
                    date_text = start_date
                    if end_date and end_date != start_date:
                        date_text = f"{start_date} - {end_date}"
            
            # Look for location elements
            location_elements = event_element.find_elements(By.CSS_SELECTOR, 
                ".location, .city, .venue, [class*='location'], [class*='city'], [data-testid*='location']")
            if location_elements:
                location_text = location_elements[0].text.strip()
            
            # Combine date and location
            if date_text and location_text:
                event_data["date_place"] = f"{date_text}, {location_text}, India"
            elif date_text:
                event_data["date_place"] = f"{date_text}, India"
            elif location_text:
                event_data["date_place"] = f"{location_text}, India"
            else:
                # Try to extract from general text
                element_text = event_element.text.lower()
                # Look for date patterns
                date_patterns = [r'\d{1,2}[-\s](jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[-\s]\d{4}']
                date_match = re.search('|'.join(date_patterns), element_text)
                if date_match:
                    event_data["date_place"] = f"{date_match.group()}, India"
                else:
                    event_data["date_place"] = "India"
        except Exception as e:
            print(f"Error extracting date and place: {e}")
            event_data["date_place"] = "India"
        
        # Extract Website (official event website / registration link)
        try:
            # Look for website/registration links
            link_elements = event_element.find_elements(By.CSS_SELECTOR, "a")
            website = "N/A"
            for link in link_elements:
                href = link.get_attribute("href")
                if href:
                    # Prioritize official website links
                    link_text = link.text.lower()
                    if any(keyword in link_text for keyword in ["website", "register", "registration", "official"]):
                        website = href
                        break
                    # Otherwise take the first valid link
                    elif website == "N/A" and href.startswith("http"):
                        website = href
            event_data["website"] = website
        except:
            event_data["website"] = "N/A"
        
        # Extract Description (short summary shown on the event page)
        try:
            element_text = event_element.text
            lines = element_text.split('\n')
            # Filter out short lines and lines that are likely metadata
            description_lines = [line.strip() for line in lines 
                               if len(line.strip()) > 20 and 
                               not any(keyword in line.lower() for keyword in 
                               ["india", "date", "time", "location", "venue", "website", "register"])]
            
            if description_lines:
                # Take the longest descriptive line
                event_data["description"] = max(description_lines, key=len)
            else:
                # Fallback to a portion of the text
                event_data["description"] = element_text[:200].strip() if len(element_text) > 10 else "N/A"
        except:
            event_data["description"] = "N/A"
        
        # Extract Event Type (Trade Show / Conference / Workshop)
        try:
            element_text = event_element.text.lower()
            if "trade" in element_text and "show" in element_text:
                event_data["event_type"] = "Trade Show"
            elif "conference" in element_text:
                event_data["event_type"] = "Conference"
            elif "workshop" in element_text:
                event_data["event_type"] = "Workshop"
            elif "expo" in element_text:
                event_data["event_type"] = "Trade Show"  # Treat expo as trade show
            elif "seminar" in element_text:
                event_data["event_type"] = "Workshop"
            else:
                event_data["event_type"] = "Trade Show"  # Default
        except:
            event_data["event_type"] = "Trade Show"
        
        # Extract Estimated Turn Out (e.g., approximate visitor or exhibitor numbers if shown)
        try:
            element_text = event_element.text.lower()
            # Look for visitor/exhibitor numbers
            # Patterns for numbers followed by visitor/exhibitor keywords
            patterns = [
                r'(\d+[,\d]*)\s*(?:visitors?|attendees?|participants?|exhibitors?|expected)',
                r'(?:expecting|anticipated)\s*(\d+[,\d]*)',
                r'(\d+[,\d]*)\s*(?:people|persons|delegates)'
            ]
            
            turnout = "N/A"
            for pattern in patterns:
                matches = re.findall(pattern, element_text)
                if matches:
                    turnout = matches[0] if isinstance(matches[0], str) else str(matches[0])
                    break
            
            # If no specific pattern found, look for any large numbers
            if turnout == "N/A":
                number_matches = re.findall(r'\d{3,}[,\d]*', element_text)
                if number_matches:
                    turnout = number_matches[0]
                    
            event_data["estimated_turnout"] = turnout
        except:
            event_data["estimated_turnout"] = "N/A"
        
        # Organizer is already extracted from the event page if available
        if "organizer" not in event_data:
            try:
                # Fallback: Try to extract from card
                organizer_selectors = [
                    "#org-name",
                    ".organizer", 
                    ".company", 
                    ".host", 
                    "[class*='organizer']", 
                    "[class*='company']"
                ]
                
                organizer = "N/A"
                for selector in organizer_selectors:
                    org_elements = event_element.find_elements(By.CSS_SELECTOR, selector)
                    if org_elements:
                        organizer = org_elements[0].text.strip()
                        break
                
                event_data["organizer"] = organizer if organizer != "" else "N/A"
            except:
                event_data["organizer"] = "N/A"
            
    except Exception as e:
        print(f"Error extracting event details: {e}")
        # Set default values for all required fields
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

def scrape_location_events(location: str) -> Dict[str, Any]:
    """
    Scrape events for a specific location
    """
    driver = None
    try:
        # Setup Chrome options
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        # chrome_options.add_argument("--headless=new")
        # Running in visible mode to see the browser
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
        # Initialize driver
        from webdriver_manager.chrome import ChromeDriverManager
        from selenium.webdriver.chrome.service import Service
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # Hide webdriver property
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        # Navigate to location-specific URL
        url = f"https://10times.com/india?location={location}"
        print(f"Scraping {location}...")
        driver.get(url)
        
        # Wait for page load
        wait = WebDriverWait(driver, 20)
        try:
            wait.until(EC.title_contains("India"))
        except TimeoutException:
            pass
        
        time.sleep(3)
        
        # Find event elements - use more specific selector based on date attributes
        # This targets actual event cards that have date information
        event_elements = driver.find_elements(By.CSS_SELECTOR, "div.box")
        
        # Filter to only elements with date data attributes
        actual_event_elements = []
        for elem in event_elements:
            try:
                date_elem = elem.find_element(By.CSS_SELECTOR, "[data-start-date][data-end-date]")
                actual_event_elements.append(elem)
            except:
                # This box doesn't have date data, skip it
                pass
        
        print(f"Found {len(event_elements)} total boxes, {len(actual_event_elements)} are actual events in {location}")
        
        # Extract event data
        events = []
        for i, event_element in enumerate(actual_event_elements[:15]):  # Limit to first 15
            try:
                event_data = extract_event_details(driver, event_element, location)
                if event_data.get("name") != "N/A":
                    events.append(event_data)
                    print(f"  [{i+1}] Extracted: {event_data['name'][:50]}")
            except Exception as e:
                print(f"  [Error processing event {i+1}]: {str(e)[:60]}")
                continue
        
        return {
            "location": location,
            "events_count": len(events),
            "events": events
        }
        
    except Exception as e:
        print(f"Error scraping {location}: {e}")
        return {"location": location, "error": str(e)}
    finally:
        if driver:
            driver.quit()

def scrape_all_locations() -> Dict[str, Any]:
    """
    Scrape events for all predefined locations
    """
    print("Starting multi-location event scraping...")
    results = {}
    
    for location in LOCATIONS:
        try:
            result = scrape_location_events(location)
            results[location] = result
            print(f"Completed {location}: {result.get('events_count', 0)} events")
            time.sleep(2)  # Be respectful with requests
        except Exception as e:
            print(f"Failed to scrape {location}: {e}")
            results[location] = {"location": location, "error": str(e)}
    
    return results

def save_results_to_json(results: Dict[str, Any], filename: str = "all_events.json"):
    """
    Save results to JSON file
    """
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"Results saved to {filename}")
    except Exception as e:
        print(f"Error saving results to JSON: {e}")

def save_results_to_csv(results: Dict[str, Any], filename: str = "all_events.csv"):
    """
    Save results to CSV file
    """
    try:
        # Define the fieldnames (column headers) in the exact order you specified
        fieldnames = [
            "location",       # Location
            "name",           # Event Name
            "date_place",     # Date & Place
            "website",        # Website
            "description",    # Description
            "event_type",     # Event Type
            "estimated_turnout",  # Estimated Turn Out
            "organizer"       # Organizer
        ]
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            # Write the header
            writer.writeheader()
            
            # Write the event data for each location
            for location, data in results.items():
                events = data.get("events", [])
                if events:
                    for event in events:
                        # Create a row with location and event data
                        row = {"location": location}
                        for key in fieldnames[1:]:  # Skip "location" as we already set it
                            row[key] = event.get(key, "N/A")
                        writer.writerow(row)
                else:
                    # Write a row with just the location and "No events found"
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
        print(f"Error saving results to CSV: {e}")

if __name__ == "__main__":
    print("Multi-Location Event Scraper for 10times.com")
    print("=" * 50)
    
    # Scrape all locations
    results = scrape_all_locations()
    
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
    save_results_to_json(results, "10times.json")
    save_results_to_csv(results, "all_locations_events.csv")
    
    print("\nSample event data:")
    for location, data in list(results.items())[:2]:
        events = data.get("events", [])
        if events:
            event = events[0]
            print(f"\n{location} - {event['name']}")
            print(f"  Date & Place: {event.get('date_place', 'N/A')}")
            print(f"  Website: {event.get('website', 'N/A')}")
            print(f"  Description: {event.get('description', 'N/A')[:50]}...")
            print(f"  Event Type: {event.get('event_type', 'N/A')}")
            print(f"  Estimated Turnout: {event.get('estimated_turnout', 'N/A')}")
            print(f"  Organizer: {event.get('organizer', 'N/A')}")
    
    print(f"\n✓ Main data saved to: 10times.json")
    print(f"✓ CSV data saved to: all_locations_events.csv")