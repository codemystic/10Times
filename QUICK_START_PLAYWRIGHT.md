# Quick Start Guide - Playwright Version

## ⚡ Get Started in 3 Steps

### Step 1: Install Playwright
```bash
pip install playwright
python -m playwright install chromium
```

### Step 2: Test Installation
```bash
python test_playwright.py
```

You should see:
```
✓ Playwright imported successfully
✓ Browser launched
✓ Page created
✓ Page loaded
✓ All tests passed!
```

### Step 3: Run a Scraper
```bash
# For date-specific scraping (recommended to start with)
python DateSpecificScraper_Playwright.py

# For multi-location scraping
python MultiLocationScraper_Playwright.py
```

## 📊 What Gets Scraped

Both scrapers extract:
- **Event Name**
- **Date & Place**
- **Website**
- **Description**
- **Event Type** (Trade Show, Conference, Workshop)
- **Estimated Turnout**
- **Organizer**

## 📁 Output Files

### DateSpecificScraper_Playwright.py
- `multi_city_events_playwright.json` - JSON format
- `multi_city_events_playwright.csv` - CSV format

### MultiLocationScraper_Playwright.py
- `10times_playwright.json` - JSON format
- `all_locations_events_playwright.csv` - CSV format

## ⚙️ Customization

### Scrape Specific Cities
Edit `DateSpecificScraper_Playwright.py`:
```python
# Line ~555
cities_to_scrape = INDIAN_CITIES[:3]  # First 3 cities
# or
cities_to_scrape = ["Mumbai", "Delhi", "Bangalore"]  # Specific cities
```

### Adjust Number of Pages
```python
# Line ~561
result = scrape_multiple_cities(cities_to_scrape, headless=True, max_pages=6)
#                                                              Change this ^^^
```

### Show Browser Window (for debugging)
```python
# Change headless=True to headless=False
result = scrape_multiple_cities(cities_to_scrape, headless=False, max_pages=6)
```

### Adjust Wait Times
If scraping is too fast/slow, edit these values:
```python
# Line ~3 in scraping function
time.sleep(3)  # Change to time.sleep(5) for slower loading
```

## 🔧 Troubleshooting

### "Import playwright could not be resolved"
```bash
pip install playwright
```

### "Executable doesn't exist"
```bash
python -m playwright install chromium
```

### Scraper finds 0 events
- Site might be using Cloudflare protection
- Try running with `headless=False` to see what's happening
- Add longer wait times
- Check if site structure changed

### Too slow
- Make sure `headless=True` is set
- Reduce number of cities/pages
- Increase your internet speed

## 📋 Comparison with Old Version

| Feature | Selenium Version | Playwright Version |
|---------|-----------------|-------------------|
| Installation | ❌ Complex (ChromeDriver) | ✅ Simple (`pip install`) |
| Speed | 🐢 Slower | ✅ Faster |
| API | 😕 Verbose | ✅ Clean |
| Auto-waiting | ❌ Manual | ✅ Built-in |
| Debugging | 😕 Limited | ✅ Excellent |
| Maintenance | ❌ Driver updates | ✅ Automatic |

## 🎯 Usage Examples

### Example 1: Scrape Just Mumbai
```python
# In DateSpecificScraper_Playwright.py
cities_to_scrape = ["Mumbai"]
result = scrape_multiple_cities(cities_to_scrape, headless=True, max_pages=3)
```

### Example 2: Scrape 10 Pages per City
```python
cities_to_scrape = INDIAN_CITIES[:5]  # First 5 cities
result = scrape_multiple_cities(cities_to_scrape, headless=True, max_pages=10)
```

### Example 3: Debug Mode
```python
cities_to_scrape = ["Delhi"]
result = scrape_multiple_cities(cities_to_scrape, headless=False, max_pages=1)
# This will show browser window
```

## 💡 Tips

1. **Start Small**: Test with 1-2 cities first
2. **Check Results**: Review JSON/CSV files after each run
3. **Headless Mode**: Use headless=True for production
4. **Error Handling**: The scrapers continue even if some cities fail
5. **Be Respectful**: Add delays between requests if needed

## 📖 Full Documentation

- **Detailed Guide**: See `README_PLAYWRIGHT.md`
- **Migration Info**: See `MIGRATION_SUMMARY.md`
- **Original Code**: Old Selenium versions still available

## 🚀 Ready to Go!

You're all set! Run your first scraper:

```bash
python DateSpecificScraper_Playwright.py
```

Happy scraping! 🎉
