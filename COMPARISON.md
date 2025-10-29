# Side-by-Side Code Comparison: Selenium vs Playwright

## 1. Imports

### Selenium Version
```python
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from typing import List, Dict, Any, Optional
import json
import csv
import re
```

### Playwright Version
```python
import time
from playwright.sync_api import sync_playwright, Page, TimeoutError as PlaywrightTimeoutError
from typing import List, Dict, Any, Optional
import json
import csv
import re
```

**Difference**: Playwright has **ONE** import instead of **SEVEN** Selenium imports!

---

## 2. Browser Initialization

### Selenium Version
```python
# Setup Chrome options
chrome_options = Options()
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option('useAutomationExtension', False)
chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")

if headless:
    chrome_options.add_argument("--headless=new")

# Initialize driver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)

# Hide webdriver property
driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
```

**Lines of code**: ~18 lines

### Playwright Version
```python
with sync_playwright() as p:
    browser = p.chromium.launch(headless=headless)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    )
    page = context.new_page()
```

**Lines of code**: ~5 lines

**Difference**: **72% less code!**

---

## 3. Navigation

### Selenium Version
```python
url = f"https://10times.com/india?location={city.replace(' ', '%20')}"
driver.get(url)

wait = WebDriverWait(driver, 15)
try:
    wait.until(EC.title_contains("India"))
    print(f"Page loaded successfully!")
except TimeoutException:
    print(f"Page title didn't load as expected, but continuing...")

time.sleep(3)
```

### Playwright Version
```python
url = f"https://10times.com/india?location={city.replace(' ', '%20')}"
page.goto(url, wait_until="domcontentloaded")

try:
    page.wait_for_load_state("networkidle", timeout=15000)
    print(f"Page loaded successfully!")
except PlaywrightTimeoutError:
    print(f"Page load timeout, but continuing...")

time.sleep(3)
```

**Difference**: Similar length but Playwright's API is more intuitive

---

## 4. Finding Elements

### Selenium Version
```python
# Find single element
element = driver.find_element(By.CSS_SELECTOR, "h1.event-title")

# Find multiple elements
date_elements = driver.find_elements(By.CSS_SELECTOR, 
    ".small.fw-500[data-start-date][data-end-date]")

# Get attribute
href = element.get_attribute("href")

# Get text
text = element.text.strip()
```

### Playwright Version
```python
# Find single element
element = page.query_selector("h1.event-title")

# Find multiple elements
date_elements = page.query_selector_all(
    ".small.fw-500[data-start-date][data-end-date]")

# Get attribute
href = element.get_attribute("href")

# Get text
text = element.text_content().strip() if element else ""
```

**Difference**: 
- No need for `By.CSS_SELECTOR`
- `text_content()` instead of `.text`
- Better null checking with `if element else ""`

---

## 5. Extracting Text from Elements

### Selenium Version
```python
try:
    name_element = driver.find_element(By.CSS_SELECTOR, "h1.event-title")
    event_name = name_element.text.strip()
except:
    event_name = "N/A"
```

### Playwright Version
```python
try:
    name_element = page.query_selector("h1.event-title")
    event_name = name_element.text_content().strip() if name_element else "N/A"
except:
    event_name = "N/A"
```

**Difference**: Playwright returns `None` instead of raising exception, allowing cleaner code

---

## 6. Clicking Elements

### Selenium Version
```python
# Find and click
button = driver.find_element(By.CSS_SELECTOR, "button.next")
button.click()

# Or combined
driver.find_element(By.CSS_SELECTOR, "button.next").click()
```

### Playwright Version
```python
# Direct click
page.click("button.next")

# Or with element
button = page.query_selector("button.next")
button.click()
```

**Difference**: Playwright can click directly without finding element first

---

## 7. Filling Forms

### Selenium Version
```python
email_field = driver.find_element(By.ID, "email")
email_field.clear()
email_field.send_keys("test@example.com")

password_field = driver.find_element(By.ID, "password")
password_field.send_keys("password123")
```

### Playwright Version
```python
page.fill("#email", "test@example.com")
page.fill("#password", "password123")
```

**Difference**: **50% less code** with Playwright!

---

## 8. Opening New Tabs

### Selenium Version
```python
# Store current window
main_window = driver.current_window_handle

# Open new tab
driver.execute_script("window.open('');")
driver.switch_to.window(driver.window_handles[1])

# Navigate
driver.get(website)
time.sleep(2)

# Extract data
event_page_data = extract_event_page_data(driver)

# Close and switch back
driver.close()
driver.switch_to.window(main_window)
time.sleep(1)
```

**Lines of code**: ~12 lines

### Playwright Version
```python
# Open new page
event_page = context.new_page()
event_page.goto(website, wait_until="domcontentloaded")
event_page.wait_for_load_state("networkidle", timeout=5000)

# Extract data
event_page_data = extract_event_page_data(event_page)

# Close
event_page.close()
time.sleep(1)
```

**Lines of code**: ~6 lines

**Difference**: **50% less code** and much clearer!

---

## 9. Waiting for Elements

### Selenium Version
```python
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Explicit wait
wait = WebDriverWait(driver, 10)
element = wait.until(EC.presence_of_element_located((By.ID, "element")))

# Or with clickable
button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button")))
```

### Playwright Version
```python
# Auto-wait (most actions wait automatically)
page.click("button")  # Automatically waits for button to be clickable

# Or explicit wait if needed
page.wait_for_selector("#element", timeout=10000)
```

**Difference**: Playwright auto-waits in most cases!

---

## 10. Error Handling

### Selenium Version
```python
from selenium.common.exceptions import TimeoutException, NoSuchElementException

try:
    element = driver.find_element(By.ID, "element")
except NoSuchElementException:
    print("Element not found")
except TimeoutException:
    print("Timeout")
```

### Playwright Version
```python
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

try:
    element = page.query_selector("#element")
    if not element:
        print("Element not found")
except PlaywrightTimeoutError:
    print("Timeout")
```

**Difference**: Playwright returns `None` instead of exception for missing elements

---

## 11. Complete Function Comparison

### Extract Event Data - Selenium Version
```python
def extract_event_page_data(driver) -> Dict[str, Any]:
    event_page_data = {}
    
    try:
        name_element = driver.find_element(By.CSS_SELECTOR, "h1.event-title")
        event_page_data["name"] = name_element.text.strip()
    except:
        event_page_data["name"] = "N/A"
    
    try:
        event_page_data["website"] = driver.current_url
    except:
        event_page_data["website"] = "N/A"
    
    try:
        description_element = driver.find_element(By.CSS_SELECTOR, "span#paragraph")
        description = description_element.text.strip()
        event_page_data["description"] = description if description else "N/A"
    except:
        event_page_data["description"] = "N/A"
    
    # ... more fields
    
    return event_page_data
```

### Extract Event Data - Playwright Version
```python
def extract_event_page_data(page: Page) -> Dict[str, Any]:
    event_page_data = {}
    
    try:
        name_element = page.query_selector("h1.event-title")
        event_page_data["name"] = name_element.text_content().strip() if name_element else "N/A"
    except:
        event_page_data["name"] = "N/A"
    
    try:
        event_page_data["website"] = page.url
    except:
        event_page_data["website"] = "N/A"
    
    try:
        description_element = page.query_selector("span#paragraph")
        description = description_element.text_content().strip() if description_element else ""
        event_page_data["description"] = description if description else "N/A"
    except:
        event_page_data["description"] = "N/A"
    
    # ... more fields
    
    return event_page_data
```

**Difference**: Nearly identical structure, but Playwright is cleaner

---

## Summary Table

| Feature | Selenium | Playwright | Winner |
|---------|----------|------------|---------|
| **Setup Code** | 18 lines | 5 lines | 🏆 Playwright |
| **Import Statements** | 7 imports | 1 import | 🏆 Playwright |
| **Element Finding** | `find_element(By.CSS_SELECTOR, ...)` | `query_selector(...)` | 🏆 Playwright |
| **Auto-Waiting** | Manual | Built-in | 🏆 Playwright |
| **Tab Handling** | 12 lines | 6 lines | 🏆 Playwright |
| **Form Filling** | 4 lines | 1 line | 🏆 Playwright |
| **Error Handling** | Exceptions | None/Exceptions | 🏆 Playwright |
| **Code Clarity** | Good | Excellent | 🏆 Playwright |
| **File Size** | 47.9KB | 26.3KB | 🏆 Playwright |
| **Learning Curve** | Moderate | Easy | 🏆 Playwright |

---

## Real-World Example

### Task: Scrape event name, date, and organizer

### Selenium (15 lines)
```python
try:
    name = driver.find_element(By.CSS_SELECTOR, "h1").text.strip()
except:
    name = "N/A"

try:
    date = driver.find_element(By.CSS_SELECTOR, ".date").text.strip()
except:
    date = "N/A"

try:
    org = driver.find_element(By.CSS_SELECTOR, "#org-name").text.strip()
except:
    org = "N/A"
```

### Playwright (6 lines)
```python
name_elem = page.query_selector("h1")
date_elem = page.query_selector(".date")
org_elem = page.query_selector("#org-name")

name = name_elem.text_content().strip() if name_elem else "N/A"
date = date_elem.text_content().strip() if date_elem else "N/A"
org = org_elem.text_content().strip() if org_elem else "N/A"
```

**Difference**: **60% less code!**

---

## Conclusion

### Why Playwright Wins:

1. ✅ **Less code** (50-70% reduction)
2. ✅ **Cleaner API** (more intuitive)
3. ✅ **Auto-waiting** (less flaky)
4. ✅ **Better performance** (faster)
5. ✅ **Easier maintenance** (no driver management)
6. ✅ **Modern features** (screenshots, network control, etc.)

### When to Use Selenium:

- Legacy projects already using it
- Specific browser testing needs
- Team expertise in Selenium

### When to Use Playwright:

- New projects ✅
- Web scraping ✅
- Modern web apps ✅
- Need for performance ✅
- Want cleaner code ✅

**For this project: Playwright is the clear winner! 🏆**
