# Door Hardware USA Configurable Scraper

A flexible web scraper for doorhardwareusa.com that allows you to select specific brands to scrape instead of the entire website.

## 🚀 Quick Start

### 1. Configure Which Brands to Scrape

**Interactive Mode (Recommended):**
```bash
python3 configure_brands.py
```

**Command Line Mode:**
```bash
# List all available brands
python3 configure_brands.py list

# Enable specific brands
python3 configure_brands.py enable "Rocky Mountain Hardware" "Baldwin" "Emtek"

# Disable specific brands
python3 configure_brands.py disable "Ashley Norton"

# Enable all brands (warning: will take many hours!)
python3 configure_brands.py enable-all

# Disable all brands
python3 configure_brands.py disable-all
```

### 2. Run the Scraper

```bash
# Run with default settings
python3 configurable_scraper.py

# List available brands first
python3 configurable_scraper.py --list-brands

# Specify custom output file
python3 configurable_scraper.py --output my_products.csv
```

## 📋 Available Brands (44 total)

### Door Hardware Brands
- **Rocky Mountain Hardware** - Premium door hardware, locksets, hinges, and accessories
- **Ashley Norton** - Solid bronze door hardware and bath accessories  
- **Baldwin** - Traditional and contemporary door hardware
- **Emtek** - Decorative door hardware and electronic locks
- **Deltana** - Door accessories, hinges, and hardware
- **Omnia** - Italian-inspired door hardware
- **FSB Door Hardware** - German engineered door hardware
- **Grandeur** - Decorative door hardware
- **Nostalgic Warehouse** - Vintage-style door hardware
- **INOX Unison Hardware** - Stainless steel door hardware
- **Karcher Design** - Stainless steel door hardware
- **LaForge** - Door hardware
- **First Impressions Custom Door Pulls** - Custom door pulls and hardware
- **FritsJurgens** - Pivot door hardware
- **Bouvet** - Door and cabinet hardware
- **Ageless Iron** - Iron door hardware
- **Agave Ironworks by Acorn Mfg** - Barn door, gate, and iron hardware

### Cabinet Hardware Brands
- **Schaub** - Cabinet hardware and accessories
- **Alno** - Cabinet hardware and pulls
- **Carpe Diem Cabinet Knobs** - Decorative cabinet knobs and pulls
- **Coastal Bronze** - Bronze door and cabinet hardware
- **Turnstyle Designs** - Custom cabinet hardware made in England
- **Vesta** - Fine cabinet hardware
- **Water Street Brass** - Cabinet hardware
- **Atlas** - Cabinet hardware
- **Topex Design** - Cabinet hardware
- **Belwith-Keeler** - Cabinet hardware and decorative accessories
- **Hafele** - Cabinet and furniture hardware
- **Hickory Hardware** - Cabinet hardware and accessories
- **Linnea** - Stainless steel door and cabinet hardware
- **RK International** - Cabinet hardware and accessories
- **Richelieu** - Cabinet hardware and accessories
- **Sietto** - Decorative glass cabinet hardware
- **Top Knobs** - Decorative cabinet knobs and pulls

### Specialty Hardware Brands
- **Soss Invisible Hinges** - Concealed hinges
- **Tectus Hinges** - Concealed hinges and installation tools
- **Anselmi Invisible Hinge** - Concealed hinges for residential doors
- **Cavilock** - Magnetic pocket door locks
- **Halliday Baillie** - Pocket door hardware
- **Accurate** - Mortise locks and pocket door hardware
- **Taymor Commercial Locks** - Commercial door hardware
- **Brass Accents** - Kickplates and door accessories
- **Pemko** - Door seals and weatherstripping
- **Hardware International** - International hardware solutions

## 📊 Output Format

The scraper generates a CSV file with the following columns:
- **Product Title** - Name of the product
- **Price** - Manufacturer's list price (when available)
- **SKU ID** - Product SKU/model number
- **Brand** - Manufacturer brand name

## ⚙️ Configuration Files

- **`complete_brands_config.json`** - Main configuration file with all 44 brands
- **`configurable_scraper.py`** - Main scraper script
- **`configure_brands.py`** - Brand configuration helper
- **`discover_brands.py`** - Tool to discover new brands (if website adds more)

## 🔧 Advanced Usage

### Custom Configuration File
```bash
python3 configurable_scraper.py --config my_custom_config.json
```

### Scraper Settings
Edit the `scraper_settings` section in the configuration file:
```json
{
  "scraper_settings": {
    "delay_between_requests": 1.0,
    "max_retries": 3,
    "timeout": 30,
    "output_filename": "doorhardware_products.csv"
  }
}
```

## 📈 Performance Estimates

- **Single brand** (e.g., Baldwin): ~5-15 minutes, ~50-200 products
- **3-5 brands**: ~15-45 minutes, ~200-1000 products  
- **10+ brands**: ~1-3 hours, ~1000+ products
- **All 44 brands**: ~8-12 hours, ~5000+ products

## 🛠️ Requirements

```bash
pip3 install beautifulsoup4 requests
```

## 💡 Tips

1. **Start small** - Enable just 1-2 brands first to test
2. **Check progress** - The scraper logs its progress in real-time
3. **Interrupt safely** - Use Ctrl+C to stop; partial results will be saved
4. **Brand matching** - You can use partial brand names (e.g., "Rocky" matches "Rocky Mountain Hardware")

## 🚨 Important Notes

- **Respect the website** - The scraper includes delays between requests
- **List prices only** - Prices shown are manufacturer's list prices; contact the company for discounted pricing
- **Large datasets** - Enabling many brands will take considerable time
- **Partial results** - If interrupted, partial results are automatically saved

## 📞 Support

If you encounter issues:
1. Check that all required packages are installed
2. Verify your internet connection
3. Try enabling fewer brands to test
4. Check the log output for specific error messages
