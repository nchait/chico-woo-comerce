# Door Hardware USA CSV-Configurable Scraper

A flexible web scraper for doorhardwareusa.com with **CSV-based configuration** for easy brand selection using Excel, Google Sheets, or any spreadsheet application.

## 🎯 Key Features

- **CSV Configuration**: Easy to edit in Excel/Google Sheets
- **44 Brands Available**: All major door and cabinet hardware manufacturers
- **Brand Column Included**: CSV output includes separate Brand column
- **Fast & Selective**: Only scrape the brands you need
- **Professional Output**: Clean CSV with Product Title, Price, SKU ID, Brand

## 🚀 Quick Start

### 1. Configure Brands (3 Easy Ways)

#### **Option A: Edit CSV in Excel/Google Sheets (Recommended)**
1. Open `brands_config.csv` in Excel or Google Sheets
2. Change `Enabled` column from `FALSE` to `TRUE` for brands you want
3. Save the file

#### **Option B: Command Line**
```bash
# Enable specific brands
python3 manage_csv_config.py enable "Baldwin" "Rocky Mountain Hardware" "Emtek"

# Disable specific brands
python3 manage_csv_config.py disable "Ashley Norton"

# List all brands
python3 manage_csv_config.py list
```

#### **Option C: Edit CSV File Directly**
```csv
Brand Name,URL,Enabled,Description
Baldwin,https://doorhardwareusa.com/manufacturers/Baldwin,TRUE,Traditional and contemporary door hardware
Rocky Mountain Hardware,https://doorhardwareusa.com/manufacturers/Rocky+Mountain+Hardware,TRUE,Premium door hardware
```

### 2. Run the Scraper

```bash
# Run with default settings
python3 csv_configurable_scraper.py

# List brands first to check configuration
python3 csv_configurable_scraper.py --list-brands

# Specify custom output file
python3 csv_configurable_scraper.py --output my_products.csv
```

## 📊 CSV Output Format

The scraper generates a CSV with these columns:
```csv
Product Title,Price,SKU ID,Brand
Entry Dead Bolt/Spring Latch Set - 2-1/2" x 5-1/2" Arched Escutcheons,$1102.00,E701/E701,Rocky Mountain Hardware
1030.402.I Distressed Oil Rubbed Bronze Door Hinge,$58.40,1030.402.I,Baldwin
Anselmi Concealed Residential Hinge - Black,$42.00,AN 170 3D AN 018,Anselmi Invisible Hinge
```

## 🏷️ Available Brands (44 Total)

### 🚪 **Door Hardware Brands**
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

### 🗄️ **Cabinet Hardware Brands**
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

### 🔧 **Specialty Hardware Brands**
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

## ⚡ Performance Estimates

- **1-2 brands**: ~5-15 minutes, ~100-500 products
- **3-5 brands**: ~15-45 minutes, ~500-1500 products  
- **10+ brands**: ~1-3 hours, ~2000+ products
- **All 44 brands**: ~8-12 hours, ~5000+ products

## 🛠️ Requirements

```bash
pip3 install beautifulsoup4 requests pandas
```

## 📁 Files

- **`brands_config.csv`** - Main configuration file (edit this!)
- **`csv_configurable_scraper.py`** - Main scraper script
- **`manage_csv_config.py`** - Command-line configuration helper

## 💡 Usage Examples

### Example 1: Scrape Just Baldwin Products
```bash
# Enable Baldwin
python3 manage_csv_config.py enable "Baldwin"

# Run scraper
python3 csv_configurable_scraper.py

# Result: doorhardware_products.csv with Baldwin products only
```

### Example 2: Scrape Multiple Premium Brands
```bash
# Enable multiple brands
python3 manage_csv_config.py enable "Rocky Mountain Hardware" "Ashley Norton" "FSB Door Hardware"

# Run scraper with custom output
python3 csv_configurable_scraper.py --output premium_hardware.csv
```

### Example 3: Cabinet Hardware Only
```bash
# Enable cabinet brands
python3 manage_csv_config.py enable "Schaub" "Top Knobs" "Hafele" "Sietto"

# Run scraper
python3 csv_configurable_scraper.py --output cabinet_hardware.csv
```

## 🔧 Advanced Configuration

### CSV File Structure
```csv
Brand Name,URL,Enabled,Description
Brand Name,Manufacturer URL,TRUE/FALSE,Brand Description
```

### Command Line Options
```bash
# Use custom config file
python3 csv_configurable_scraper.py --config my_brands.csv

# List brands from custom config
python3 manage_csv_config.py --config my_brands.csv list
```

## 🚨 Important Notes

- **Prices are manufacturer list prices** - Contact company for discounted pricing
- **Respect rate limits** - Scraper includes 1-second delays between requests
- **Large datasets take time** - Enable fewer brands for faster results
- **Partial results saved** - If interrupted, partial results are automatically saved
- **Brand column included** - Output CSV includes separate Brand column for easy filtering

## 📞 Troubleshooting

**No products extracted?**
- Check that brands are enabled: `python3 csv_configurable_scraper.py --list-brands`
- Verify internet connection
- Try enabling fewer brands to test

**CSV file won't open?**
- Make sure you have pandas installed: `pip3 install pandas`
- Check file permissions

**Scraper running too slow?**
- Reduce number of enabled brands
- Check your internet connection speed

---

## 🎉 Ready to Use!

The CSV configuration system makes it super easy to select exactly which brands you want to scrape. Just edit the CSV file in your favorite spreadsheet application and run the scraper!
