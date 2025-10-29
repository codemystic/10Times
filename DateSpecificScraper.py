import time
from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext, TimeoutError as PlaywrightTimeoutError
from typing import List, Dict, Any, Optional
import json
import csv
import re

# Define Indian cities to scrape
INDIAN_CITIES = [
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
    # We need to make sure the event is actually happening in India, not just marked as such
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
            # Look for the visitors link: a[href*='/visitors'][class*='text-decoration-none']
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

def scrape_events_for_city(city: str, headless: bool = True, max_pages: int = 6) -> Dict[str, Any]:
    """
    Scrape all events for a specific city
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
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
        # Add headless mode if requested
        if headless:
            # Disabled headless mode - running in visible mode
            # chrome_options.add_argument("--headless=new")
            print(f"[{city}] Running in visible mode")
        else:
            print(f"[{city}] Running in visible mode")
        
        # Initialize driver
        from webdriver_manager.chrome import ChromeDriverManager
        from selenium.webdriver.chrome.service import Service
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # Hide webdriver property
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        # Login to 10times.com (if needed)
        # Note: You'll need to provide the password or handle authentication manually
        # login_to_10times(driver, "innovatewithai36@gmail.com")
        
        # Construct URL for the specific city
        url = f"https://10times.com/india?location={city.replace(' ', '%20')}"
        print(f"[{city}] Navigating to {url}...")
        driver.get(url)
        
        # Wait for page to load (reduced timeout for efficiency)
        wait = WebDriverWait(driver, 15)
        try:
            wait.until(EC.title_contains("India"))
            print(f"[{city}] Page loaded successfully!")
        except TimeoutException:
            print(f"[{city}] Page title didn't load as expected, but continuing...")
        
        # Wait a bit for the page to fully load
        time.sleep(3)
        
        all_events = []
        page_number = 1
        # Set max_pages to 6 as requested
        max_pages = min(max_pages, 6)  # Limit to 6 pages as requested
        
        while page_number <= max_pages:
            print(f"[{city}] Scraping page {page_number}...")
            
            # Look specifically for elements with the date attributes you mentioned
            print(f"[{city}] Looking for events with specific date attributes...")
            
            # Target the specific date elements with data attributes
            date_elements = driver.find_elements(By.CSS_SELECTOR, 
                ".small.fw-500[data-start-date][data-end-date], [data-start-date][data-end-date]")
            
            print(f"[{city}] Found {len(date_elements)} date elements with data attributes on page {page_number}")
            
            events = []
            for i, date_element in enumerate(date_elements):  # Process all elements on the page
                try:
                    # Refresh the element reference to avoid stale element errors
                    try:
                        date_elements_refreshed = driver.find_elements(By.CSS_SELECTOR, 
                            ".small.fw-500[data-start-date][data-end-date], [data-start-date][data-end-date]")
                        if i < len(date_elements_refreshed):
                            date_element = date_elements_refreshed[i]
                        else:
                            continue
                    except:
                        pass
                    
                    # Get the date attributes
                    start_date = date_element.get_attribute("data-start-date")
                    end_date = date_element.get_attribute("data-end-date")
                    status = date_element.get_attribute("data-status")
                    # ... extract date_place from formatted_date
                    
                    # Try to find the parent event container (go up a few levels to find the event box)
                    parent = date_element
                    event_container = None
                    
                    # Look for the event box container
                    for level in range(5):  # Go up to 5 levels
                        try:
                            parent = parent.find_element(By.XPATH, "./..")
                            # Check if this parent is an event container
                            parent_class = parent.get_attribute("class")
                            if (parent.find_elements(By.CSS_SELECTOR, "h1,h2,h3,h4") or 
                                parent.find_elements(By.CSS_SELECTOR, "a[href*='event']") or
                                parent.find_elements(By.CSS_SELECTOR, "a[href*='expo']") or
                                (parent_class and "box" in parent_class)):
                                event_container = parent
                                break
                        except:
                            break
                    
                    # If we didn't find a specific container, use the immediate parent
                    if not event_container:
                        event_container = date_element.find_element(By.XPATH, "./..")
                    
                    # Extract event name from container
                    event_name = "N/A"
                    try:
                        # Look for heading elements first
                        heading = event_container.find_element(By.CSS_SELECTOR, "h1,h2,h3,h4")
                        event_name = heading.text.strip()
                    except:
                        try:
                            # Look for links with event names
                            links = event_container.find_elements(By.CSS_SELECTOR, "a")
                            for link in links:
                                href = link.get_attribute("href")
                                text = link.text.strip()
                                # Prioritize links that seem to be for events
                                if href and ("event" in href or "expo" in href) and text:
                                    event_name = text
                                    break
                                elif text and len(text) > 3:
                                    event_name = text
                        except:
                            pass
                    
                    # Extract location from container
                    location = city  # Use the city we're scraping for
                    try:
                        # Look for location elements
                        location_elements = event_container.find_elements(By.CSS_SELECTOR, 
                            ".location, .city, .venue, [class*='location'], [class*='city']")
                        if location_elements:
                            extracted_location = location_elements[0].text.strip()
                            if extracted_location:
                                location = extracted_location
                    except:
                        pass
                    
                    # Extract website/link
                    website = "N/A"
                    try:
                        # Look for the main event link with higher priority
                        links = event_container.find_elements(By.CSS_SELECTOR, "a")
                        for link in links:
                            href = link.get_attribute("href")
                            if href:
                                # Prioritize direct event links
                                if "10times.com" in href and ("/event/" in href or "/expo/" in href or "/exhibition/" in href):
                                    website = href
                                    break
                                # Then look for any 10times.com links
                                elif "10times.com" in href and website == "N/A":
                                    website = href
                                # Finally, any HTTP links if we still don't have one
                                elif href.startswith("http") and website == "N/A":
                                    website = href
                    except:
                        pass
                    
                    # If we found a valid event link, click on it and navigate to the event page
                    organizer = "N/A"
                    estimated_turnout = "N/A"
                    event_page_description = "N/A"
                    event_page_type = "Trade Show"
                    
                    if event_name != "N/A" and website != "N/A" and website.startswith("http"):
                        try:
                            print(f"[{city}]   [CLICK] {event_name[:50]}")
                            print(f"[{city}]   [NAVIGATE] To event page...")
                            
                            # Store current window handle
                            main_window = driver.current_window_handle
                            
                            # Open event page in new tab
                            driver.execute_script("window.open('');")
                            driver.switch_to.window(driver.window_handles[1])
                            
                            # Navigate to the event page
                            driver.get(website)
                            time.sleep(2)  # Wait for page to load
                            
                            # Extract enriched data from the event page
                            event_page_data = extract_event_page_data(driver)
                            
                            # Use extracted page data
                            organizer = event_page_data.get("organizer", "N/A")
                            estimated_turnout = event_page_data.get("estimated_turnout", "N/A")
                            event_page_description = event_page_data.get("description", "N/A")
                            event_page_type = event_page_data.get("event_type", "Trade Show")
                            
                            # Close the event page tab and switch back to main page
                            driver.close()
                            driver.switch_to.window(main_window)
                            time.sleep(1)  # Brief pause before processing next event
                            
                        except Exception as nav_error:
                            print(f"[{city}]   [ERROR] Navigation failed: {str(nav_error)[:80]}")
                            # Make sure we're back on the main page
                            try:
                                window_handles = driver.window_handles
                                if window_handles:
                                    driver.switch_to.window(window_handles[0])
                            except:
                                pass
                    
                    # If we still don't have a website, try to construct it from the event name
                    if website == "N/A":
                        try:
                            # Try to create a URL-friendly version of the event name
                            if event_name != "N/A":
                                # Convert to lowercase and replace spaces with hyphens
                                event_slug = event_name.lower().replace(" ", "-").replace("/", "-")
                                # Remove special characters
                                event_slug = re.sub(r'[^a-z0-9\-]', '', event_slug)
                                website = f"https://10times.com/{event_slug}"
                        except:
                            pass
                    
                    # Extract description
                    description = "N/A"
                    try:
                        # Get the text content but limit its length
                        container_text = event_container.text.strip()
                        if container_text:
                            # Truncate if too long but keep meaningful content
                            description = container_text[:500] + "..." if len(container_text) > 500 else container_text
                    except:
                        pass
                    
                    # Extract event type
                    event_type = "Trade Show"  # Default
                    try:
                        container_text = event_container.text.lower()
                        if "trade" in container_text and "show" in container_text:
                            event_type = "Trade Show"
                        elif "conference" in container_text:
                            event_type = "Conference"
                        elif "workshop" in container_text:
                            event_type = "Workshop"
                        elif "expo" in container_text:
                            event_type = "Trade Show"  # Treat expo as trade show
                        elif "seminar" in container_text:
                            event_type = "Workshop"
                        elif "summit" in container_text:
                            event_type = "Summit"
                        elif "fair" in container_text:
                            event_type = "Fair"
                    except:
                        pass
                    
                    # Extract estimated turnout
                    estimated_turnout = "N/A"
                    try:
                        container_text = event_container.text
                        # Look for numbers that might represent attendance
                        # Patterns for numbers followed by visitor/exhibitor keywords
                        patterns = [
                            r'(\d+[,\d]*)\s*(?:visitors?|attendees?|participants?|exhibitors?|expected|register|interested)',
                            r'(?:expecting|anticipated)\s*(\d+[,\d]*)',
                            r'(\d+[,\d]*)\s*(?:people|persons|delegates|members)'
                        ]
                        
                        for pattern in patterns:
                            matches = re.findall(pattern, container_text.lower())
                            if matches:
                                # Get the first match
                                estimated_turnout = matches[0] if isinstance(matches[0], str) else str(matches[0])
                                break
                        
                        # If no specific pattern found, look for any large numbers
                        if estimated_turnout == "N/A":
                            # Look for large numbers (3+ digits)
                            large_numbers = re.findall(r'\b\d{3,}\b', container_text)
                            if large_numbers:
                                # Instead of filtering out 2025, we should look for actual turnout numbers
                                # Look for numbers that are more likely to be attendance figures
                                valid_numbers = []
                                for num in large_numbers:
                                    num_value = int(num.replace(',', ''))
                                    # Filter out years and small numbers, but keep plausible attendance numbers
                                    if num_value > 100 and num_value < 1000000 and num_value != 2025:
                                        valid_numbers.append(num)
                                
                                if valid_numbers:
                                    estimated_turnout = valid_numbers[0]
                    except:
                        pass
                    
                    # Extract organizer - improved logic with event page navigation
                    organizer = "N/A"
                    try:
                        # Approach 1: Look for organizer-specific elements with more specific selectors
                        organizer_selectors = [
                            "#org-name", 
                            ".org-name", 
                            "[id*='org']", 
                            "[class*='org']", 
                            ".organizer-name",
                            ".organizer",
                            ".company-name",
                            ".host-name",
                            ".company",
                            "strong"
                        ]
                        
                        # First try to find the specific #org-name element
                        org_name_elements = event_container.find_elements(By.CSS_SELECTOR, "#org-name")
                        if org_name_elements:
                            org_text = org_name_elements[0].text.strip()
                            if org_text and len(org_text) > 2:
                                organizer = org_text
                        else:
                            # If no #org-name, try other selectors
                            for selector in organizer_selectors:
                                try:
                                    org_elements = event_container.find_elements(By.CSS_SELECTOR, selector)
                                    if org_elements:
                                        for org_elem in org_elements:
                                            org_text = org_elem.text.strip()
                                            if org_text and len(org_text) > 2:
                                                # Check if this looks like a company/organizer name
                                                if not any(word in org_text.lower() for word in 
                                                    ['organizer', 'contact', 'send', 'request', 'ask', 'total', 'followers', 'events', 'interested', 'register']):
                                                    # Check if it looks like a company name
                                                    if any(keyword in org_text.lower() for keyword in 
                                                        ['ltd', 'llc', 'inc', 'corp', 'pvt', 'private', 'company', 'exhibitions', 'associations', 'foundation', 'corporation', 'india']):
                                                        organizer = org_text
                                                        break
                                                    # If we don't find company indicators, take the first valid text
                                                    elif organizer == "N/A":
                                                        organizer = org_text
                                        if organizer != "N/A":
                                            break
                                except:
                                    continue
                        
                        # Approach 2: Look for links to company pages
                        if organizer == "N/A":
                            try:
                                company_links = event_container.find_elements(By.CSS_SELECTOR, "a[href*='/company/']")
                                if company_links:
                                    org_text = company_links[0].text.strip()
                                    if org_text and len(org_text) > 2:
                                        organizer = org_text
                            except:
                                pass
                                
                    except Exception as org_error:
                        print(f"[{city}] Error extracting organizer: {org_error}")
                    
                    # Create properly formatted date_place field
                    # Extract actual location information instead of defaulting to "India"
                    actual_location = location if location != "N/A" else city
                    actual_date = ""  # Date will be extracted from date_place if available
                    
                    # Create date_place based on actual event location
                    if actual_location:
                        date_place = f"{actual_location}"
                    else:
                        date_place = f"{city}, India"
                    
                    # Create event data with all required fields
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
                        # Check if this is an Indian event
                        if is_indian_event(event_data):
                            # Avoid duplicates by checking name and dates
                            is_duplicate = False
                            for existing_event in events:
                                if (existing_event["name"] == event_data["name"]):
                                    is_duplicate = True
                                    break
                            
                            if not is_duplicate:
                                events.append(event_data)
                                print(f"[{city}] Extracted Indian event: {event_name} - {date_place}")
                        else:
                            print(f"[{city}] Skipping non-Indian event: {event_name} - {date_place}")
                        
                except Exception as e:
                    print(f"[{city}] Error processing date element {i}: {e}")
                    continue
            
            # Add events from this page to all events
            all_events.extend(events)
            print(f"[{city}] Extracted {len(events)} Indian events from page {page_number}")
            
            # Look for pagination controls and next page link
            try:
                # Look for pagination elements
                pagination_elements = driver.find_elements(By.CSS_SELECTOR, 
                    ".pagination, .pager, [class*='pagination'], [class*='pager']")
                
                print(f"[{city}] Found {len(pagination_elements)} pagination elements")
                
                next_page_found = False
                if pagination_elements:
                    # Look for "Next" button or page numbers
                    next_buttons = driver.find_elements(By.XPATH, 
                        "//a[contains(text(), 'Next') or contains(text(), 'next') or contains(text(), '>') or @rel='next']")
                    
                    print(f"[{city}] Found {len(next_buttons)} next buttons")
                    
                    if next_buttons:
                        next_button = next_buttons[0]
                        # Check if the next button is enabled (not disabled)
                        class_attr = next_button.get_attribute("class")
                        if next_button.is_enabled() and (class_attr is None or "disabled" not in str(class_attr)):
                            print(f"[{city}] Clicking next page button for page {page_number + 1}")
                            next_button.click()
                            time.sleep(3)  # Reduced wait time
                            page_number += 1
                            next_page_found = True
                        else:
                            print(f"[{city}] Next button is disabled or not enabled")
                
                # If we didn't find a next button, look for specific page number links
                if not next_page_found:
                    page_links = driver.find_elements(By.CSS_SELECTOR, 
                        "a[href*='page='], .pagination a, .pager a")
                    print(f"[{city}] Found {len(page_links)} page links")
                    
                    next_page_link = None
                    
                    for link in page_links:
                        try:
                            link_text = link.text.strip()
                            if link_text.isdigit() and int(link_text) == page_number + 1:
                                next_page_link = link
                                break
                        except:
                            continue
                    
                    if next_page_link and next_page_link.is_enabled():
                        print(f"[{city}] Clicking page {page_number + 1} link")
                        next_page_link.click()
                        time.sleep(3)  # Reduced wait time
                        page_number += 1
                        next_page_found = True
                
                # If no next page found, we've reached the end
                if not next_page_found:
                    print(f"[{city}] No more pages found. Finished scraping.")
                    break
                    
            except Exception as e:
                print(f"[{city}] Error handling pagination: {e}")
                print(f"[{city}] Finished scraping.")
                break
            
            # Safety check to prevent infinite loops
            if page_number > max_pages:
                print(f"[{city}] Reached maximum page limit ({max_pages}). Stopping.")
                break
        
        print(f"[{city}] Successfully extracted {len(all_events)} Indian events from {min(page_number, max_pages)} pages")
        
        return {
            "city": city,
            "url": url,
            "events_count": len(all_events),
            "events": all_events,
            "pages_scraped": min(page_number, max_pages),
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
    finally:
        if driver:
            driver.quit()
            print(f"[{city}] WebDriver closed.")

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
    Save events data to CSV file with all the fields including the new date attributes
    """
    try:
        if not events:
            print("No events to save to CSV")
            return
            
        # Define fieldnames in the exact order as requested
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
                # Filter to only include the fields we want
                filtered_event = {key: event.get(key, "N/A") for key in fieldnames}
                writer.writerow(filtered_event)
        
        print(f"Events saved to {filename}")
    except Exception as e:
        print(f"Error saving to CSV: {e}")

def save_events_to_csv_with_date_attributes(events: List[Dict[str, Any]], filename: str = "multi_city_events_detailed.csv"):
    """
    Save events data to CSV file including the date attributes
    """
    try:
        if not events:
            print("No events to save to CSV")
            return
            
        # Define fieldnames including the new date attributes
        fieldnames = [
            "name",
            "date_place", 
            "website",
            "description",
            "event_type",
            "estimated_turnout",
            "organizer",
            "start_date",
            "end_date",
            "status",
            "formatted_date"
        ]
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for event in events:
                # Filter to only include the fields we want
                filtered_event = {key: event.get(key, "N/A") for key in fieldnames}
                writer.writerow(filtered_event)
        
        print(f"Events saved to {filename}")
    except Exception as e:
        print(f"Error saving to CSV: {e}")

def extract_estimated_turnout_with_user_method():
    """
    Extract estimated turnout information using the user's provided method
    """
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
    import time
    from webdriver_manager.chrome import ChromeDriverManager

    # ---------- Setup ----------
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--headless=new")  # Adding headless mode for background operation
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    # Using webdriver-manager to handle ChromeDriver automatically
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    # Hide webdriver property
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    try:
        print("Opening 10times website...")
        # Step 1: Open 10times website
        driver.get("https://10times.com/")
        
        # Add a longer wait time
        time.sleep(5)

        print("Selecting location as India...")
        # Step 2: Select location as India
        # Wait for the location input
        location_input = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[placeholder='Search for location']"))
        )
        location_input.clear()
        location_input.send_keys("India")

        # Wait for the suggestion dropdown and click first suggestion
        suggestion = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "div.autocomplete-suggestions div.autocomplete-suggestion"))
        )
        suggestion.click()

        # Wait for events to load
        print("Waiting for events to load...")
        time.sleep(10)

        print("Clicking the first event...")
        # Step 3: Click the first event name
        first_event = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "a.event-card"))
        )
        event_name = first_event.text
        first_event.click()

        print("Navigating to About section...")
        # Step 4: Navigate to About section
        # Try multiple selectors for the About tab
        about_tab = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'About')] | //span[contains(text(), 'About')]"))
        )
        about_tab.click()

        print("Scraping Estimated Turnout information...")
        # Step 5: Scrape Estimated Turnout information
        # Try multiple approaches to find the estimated turnout
        try:
            estimated_turnout = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, "//div[contains(text(), 'Estimated Turnout')]/following-sibling::div | //h2[contains(text(), 'Estimated Turnout')]/following-sibling::*"))
            )
        except TimeoutException:
            # Try alternative approach
            estimated_turnout = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Estimated Turnout')]/following-sibling::* | //*[contains(text(), 'Estimated Turnout')]/../*[2]"))
            )
        
        print(f"Event: {event_name}")
        print(f"Estimated Turnout: {estimated_turnout.text}")
        
        return {
            "event_name": event_name,
            "estimated_turnout": estimated_turnout.text
        }

    except TimeoutException as e:
        print("Timeout Error:", e)
        return {"error": f"Timeout Error: {str(e)}"}
    except NoSuchElementException as e:
        print("Element Not Found Error:", e)
        return {"error": f"Element Not Found Error: {str(e)}"}
    except Exception as e:
        print("Error:", e)
        return {"error": str(e)}

    finally:
        driver.quit()

if __name__ == "__main__":
    print("Multi-City Event Scraper for 10times.com")
    print("=" * 50)
    
    # Add the new function call to demonstrate the user's method
    print("Extracting estimated turnout using user's method...")
    result = extract_estimated_turnout_with_user_method()
    if "error" in result:
        print(f"Error extracting turnout: {result['error']}")
    else:
        print(f"Successfully extracted turnout for: {result['event_name']}")
        print(f"Estimated Turnout: {result['estimated_turnout']}")
    
    print("\n" + "=" * 50)
    
    # Use a subset of cities for testing, or use all cities by uncommenting the line below
    cities_to_scrape = INDIAN_CITIES[:3]  # For testing: first 3 cities
    # cities_to_scrape = INDIAN_CITIES  # For full scraping: all cities
    
    print(f"Scraping events for {len(cities_to_scrape)} cities...")
    print(f"Will scrape up to 6 pages per city as requested.")
    
    # Run in headless mode for efficiency
    result = scrape_multiple_cities(cities_to_scrape, headless=True, max_pages=6)
    
    # Display summary
    print("\n" + "=" * 60)
    print("SCRAPING RESULTS SUMMARY")
    print("=" * 60)
    
    print(f"Cities processed: {result.get('cities_processed', 0)}")
    print(f"Total events found: {result.get('total_events', 0)}")
    
    # Show first 10 events with organizer information
    print("\nFirst 10 Events:")
    for i, event in enumerate(result.get("combined_events", [])[:10], 1):
        print(f"\n{i}. {event.get('name', 'N/A')}")
        print(f"   Date & Place: {event.get('date_place', 'N/A')}")
        print(f"   Website: {event.get('website', 'N/A')}")
        print(f"   Event Type: {event.get('event_type', 'N/A')}")
        print(f"   Estimated Turnout: {event.get('estimated_turnout', 'N/A')}")
        print(f"   Organizer: {event.get('organizer', 'N/A')}")
        if event.get('start_date') != "N/A":
            print(f"   Start Date: {event.get('start_date', 'N/A')}")
            print(f"   End Date: {event.get('end_date', 'N/A')}")
            print(f"   Status: {event.get('status', 'N/A')}")
    
    # Save results
    save_events_to_json(result, "10times.json")
    save_events_to_csv(result.get("combined_events", []), "multi_city_events.csv")
    save_events_to_csv_with_date_attributes(result.get("combined_events", []), "multi_city_events_detailed.csv")
    print(f"\n✓ Main data saved to: 10times.json")
    print(f"✓ CSV data saved to: multi_city_events.csv")
    print(f"✓ Detailed CSV saved to: multi_city_events_detailed.csv")