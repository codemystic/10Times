# 10Times Scraper - Playwright Version

This repository now includes Playwright-based scrapers that replace Selenium and BeautifulSoup.

## What Changed?

The following files have been migrated to use Playwright:

1. **DateSpecificScraper_Playwright.py** - Replaces DateSpecificScraper.py
2. **MultiLocationScraper_Playwright.py** - Replaces MultiLocationScraper.py

## Benefits of Playwright

- **Faster**: Playwright is generally faster than Selenium
- **More Reliable**: Better handling of dynamic content and modern web apps
- **Built-in Waiting**: Smart auto-waiting for elements reduces flakiness
- **Modern API**: Cleaner, more intuitive API
- **Better DevTools**: Enhanced debugging capabilities
- **No Driver Management**: No need for ChromeDriver/GeckoDriver management

## Installation

### 1. Install Playwright

```bash
pip install playwright
```

### 2. Install Browser Binaries

After installing Playwright, you need to install the browser binaries:

```bash
playwright install chromium
```

Or install all browsers:

```bash
playwright install
```

### Alternative: Use requirements file

```bash
pip install -r requirements_playwright.txt
playwright install chromium
```

## Usage

### DateSpecificScraper (Playwright Version)

```bash
python DateSpecificScraper_Playwright.py
```

This scraper:
- Scrapes events for specific Indian cities
- Processes up to 6 pages per city
- Extracts: name, date_place, website, description, event_type, estimated_turnout, organizer
- Outputs: `multi_city_events_playwright.json` and `multi_city_events_playwright.csv`

### MultiLocationScraper (Playwright Version)

```bash
python MultiLocationScraper_Playwright.py
```

This scraper:
- Scrapes events for all predefined Indian locations
- Limits to 15 events per location
- Extracts the same fields as above
- Outputs: `10times_playwright.json` and `all_locations_events_playwright.csv`

## Configuration

### Headless Mode

Both scrapers run in headless mode by default. To see the browser:

```python
# In DateSpecificScraper_Playwright.py
result = scrape_multiple_cities(cities_to_scrape, headless=False, max_pages=6)

# In MultiLocationScraper_Playwright.py
results = scrape_all_locations(headless=False)
```

### Number of Cities/Pages

```python
# Scrape specific cities
cities_to_scrape = INDIAN_CITIES[:3]  # First 3 cities
# cities_to_scrape = INDIAN_CITIES  # All cities

# Adjust max pages
result = scrape_multiple_cities(cities_to_scrape, headless=True, max_pages=6)
```

## Key Differences from Selenium Version

### 1. No WebDriver Manager
- No need for `webdriver_manager` or `ChromeDriver`
- Playwright manages browsers automatically

### 2. Different Selectors
```python
# Selenium
driver.find_element(By.CSS_SELECTOR, "h1")
driver.find_elements(By.CSS_SELECTOR, ".event")

# Playwright
page.query_selector("h1")
page.query_selector_all(".event")
```

### 3. Auto-Waiting
```python
# Selenium - Manual waits
wait = WebDriverWait(driver, 10)
wait.until(EC.presence_of_element_located((By.ID, "element")))

# Playwright - Auto-waits
page.click("button")  # Automatically waits for button to be clickable
```

### 4. Page Context
```python
# Selenium
driver.execute_script("window.open('');")
driver.switch_to.window(driver.window_handles[1])

# Playwright
event_page = context.new_page()
event_page.goto(url)
```

## Troubleshooting

### Playwright Not Found
```bash
pip install playwright
playwright install chromium
```

### Browser Binary Issues
```bash
# Reinstall browsers
playwright install --force chromium
```

### Slow Performance
- Make sure you're running in headless mode
- Reduce the number of cities/locations being scraped
- Adjust wait times if network is slow

### Element Not Found
- Playwright has built-in auto-waiting
- If issues persist, increase timeout: `page.wait_for_selector("selector", timeout=30000)`

## Migration Notes

If you want to migrate existing Selenium code to Playwright:

1. Replace `webdriver` imports with `playwright.sync_api`
2. Replace `driver.find_element()` with `page.query_selector()`
3. Replace `driver.find_elements()` with `page.query_selector_all()`
4. Use `page.goto()` instead of `driver.get()`
5. Use `page.click()` instead of `element.click()`
6. Use `page.fill()` instead of `element.send_keys()`
7. Text extraction: `element.text_content()` instead of `element.text`

## Original Files

The original Selenium-based files are still available:
- `DateSpecificScraper.py`
- `MultiLocationScraper.py`

## License

Same as the original project.
