#!/usr/bin/env python3
"""
Brand Discovery Tool
Automatically discovers all brands from doorhardwareusa.com and creates a complete configuration file
"""

import requests
import json
import re
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, unquote
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BrandDiscoverer:
    def __init__(self):
        self.base_url = "https://doorhardwareusa.com"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.brands = {}
    
    def get_page(self, url: str) -> BeautifulSoup:
        """Fetch and parse a webpage"""
        try:
            logger.info(f"Fetching: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            return None
    
    def extract_brand_name_from_url(self, url: str) -> str:
        """Extract clean brand name from manufacturer URL"""
        # Extract the brand part from URL like /manufacturers/Rocky+Mountain+Hardware
        parts = url.split('/')
        if 'manufacturers' in parts:
            idx = parts.index('manufacturers')
            if idx + 1 < len(parts):
                brand_encoded = parts[idx + 1]
                # Decode URL encoding and replace + with spaces
                brand_name = unquote(brand_encoded).replace('+', ' ')
                # Clean up trailing spaces and special characters
                brand_name = brand_name.strip(' +')
                return brand_name
        return ""
    
    def discover_brands_from_all_brands_page(self):
        """Discover brands from the main all-brands page"""
        all_brands_url = f"{self.base_url}/all-brands.php"
        soup = self.get_page(all_brands_url)
        
        if not soup:
            logger.error("Failed to load all-brands page")
            return
        
        # Find all manufacturer links
        manufacturer_links = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            if '/manufacturers/' in href:
                full_url = urljoin(self.base_url, href)
                manufacturer_links.append(full_url)
        
        # Remove duplicates
        manufacturer_links = list(set(manufacturer_links))
        logger.info(f"Found {len(manufacturer_links)} manufacturer links from all-brands page")
        
        for url in manufacturer_links:
            brand_name = self.extract_brand_name_from_url(url)
            if brand_name and brand_name not in self.brands:
                self.brands[brand_name] = {
                    "url": url,
                    "enabled": False,
                    "description": f"{brand_name} hardware and accessories"
                }
    
    def discover_brands_from_navigation(self):
        """Discover additional brands from main navigation"""
        main_page_url = f"{self.base_url}/"
        soup = self.get_page(main_page_url)
        
        if not soup:
            logger.error("Failed to load main page")
            return
        
        # Look for manufacturer links in navigation
        manufacturer_links = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            if '/manufacturers/' in href:
                full_url = urljoin(self.base_url, href)
                manufacturer_links.append(full_url)
        
        # Remove duplicates
        manufacturer_links = list(set(manufacturer_links))
        logger.info(f"Found {len(manufacturer_links)} additional manufacturer links from navigation")
        
        for url in manufacturer_links:
            brand_name = self.extract_brand_name_from_url(url)
            if brand_name and brand_name not in self.brands:
                self.brands[brand_name] = {
                    "url": url,
                    "enabled": False,
                    "description": f"{brand_name} hardware and accessories"
                }
    
    def enhance_brand_descriptions(self):
        """Enhance brand descriptions with more specific information"""
        brand_descriptions = {
            "Rocky Mountain Hardware": "Premium door hardware, locksets, hinges, and accessories",
            "Ashley Norton": "Solid bronze door hardware and bath accessories",
            "Baldwin": "Traditional and contemporary door hardware",
            "Emtek": "Decorative door hardware and electronic locks",
            "Deltana": "Door accessories, hinges, and hardware",
            "Omnia": "Italian-inspired door hardware",
            "FSB Door Hardware": "German engineered door hardware",
            "Linnea": "Stainless steel door and cabinet hardware",
            "Schaub": "Cabinet hardware and accessories",
            "Grandeur": "Decorative door hardware",
            "Accurate": "Mortise locks and pocket door hardware",
            "Alno": "Cabinet hardware and pulls",
            "Brass Accents": "Kickplates and door accessories",
            "Carpe Diem Cabinet Knobs": "Decorative cabinet knobs and pulls",
            "Coastal Bronze": "Bronze door and cabinet hardware",
            "Soss Invisible Hinges": "Concealed hinges",
            "Taymor Commercial Locks": "Commercial door hardware",
            "Tectus Hinges": "Concealed hinges and installation tools",
            "Anselmi Invisible Hinge": "Concealed hinges for residential doors",
            "Turnstyle Designs": "Custom cabinet hardware made in England",
            "Vesta": "Fine cabinet hardware",
            "Water Street Brass": "Cabinet hardware",
            "First Impressions Custom Door Pulls": "Custom door pulls and hardware",
            "FritsJurgens": "Pivot door hardware",
            "Bouvet": "Door and cabinet hardware",
            "Cavilock": "Magnetic pocket door locks",
            "Karcher Design": "Stainless steel door hardware",
            "LaForge": "Door hardware",
            "Halliday Baillie": "Pocket door hardware",
            "INOX Unison Hardware": "Stainless steel door hardware",
            "Ageless Iron": "Iron door hardware",
            "Agave Ironworks by Acorn Mfg": "Barn door, gate, and iron hardware by Acorn Manufacturing",
            "Hafele": "Cabinet and furniture hardware",
            "Nostalgic Warehouse": "Vintage-style door hardware",
            "Pemko": "Door seals and weatherstripping",
            "Atlas": "Cabinet hardware",
            "Topex Design": "Cabinet hardware",
            "Belwith-Keeler": "Cabinet hardware and decorative accessories",
            "Hardware International": "International hardware solutions",
            "Hickory Hardware": "Cabinet hardware and accessories",
            "Richelieu": "Cabinet hardware and accessories",
            "RK International": "Cabinet hardware and accessories",
            "Sietto": "Decorative glass cabinet hardware",
            "Top Knobs": "Decorative cabinet knobs and pulls"
        }
        
        for brand_name, brand_info in self.brands.items():
            if brand_name in brand_descriptions:
                brand_info["description"] = brand_descriptions[brand_name]
    
    def discover_all_brands(self):
        """Main method to discover all brands"""
        logger.info("Starting brand discovery...")
        
        # Discover from all-brands page
        self.discover_brands_from_all_brands_page()
        
        # Discover from navigation
        self.discover_brands_from_navigation()
        
        # Enhance descriptions
        self.enhance_brand_descriptions()
        
        logger.info(f"Discovery complete! Found {len(self.brands)} total brands")
        
        # Sort brands alphabetically
        self.brands = dict(sorted(self.brands.items()))
        
        return self.brands
    
    def save_config(self, filename: str = "complete_brands_config.json"):
        """Save discovered brands to configuration file"""
        config = {
            "brands": self.brands,
            "scraper_settings": {
                "delay_between_requests": 1.0,
                "max_retries": 3,
                "timeout": 30,
                "output_filename": "doorhardware_products.csv"
            }
        }
        
        with open(filename, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"Configuration saved to {filename}")
        return filename
    
    def print_brands_summary(self):
        """Print a summary of discovered brands"""
        print(f"\n=== Discovered {len(self.brands)} Brands ===")
        for i, (brand_name, brand_info) in enumerate(self.brands.items(), 1):
            print(f"{i:2d}. {brand_name}")
            print(f"    URL: {brand_info['url']}")
            print(f"    Description: {brand_info['description']}")
            print()

def main():
    discoverer = BrandDiscoverer()
    
    try:
        # Discover all brands
        brands = discoverer.discover_all_brands()
        
        # Print summary
        discoverer.print_brands_summary()
        
        # Save configuration
        config_file = discoverer.save_config()
        
        print(f"✅ Brand discovery completed!")
        print(f"📊 Total brands found: {len(brands)}")
        print(f"💾 Configuration saved to: {config_file}")
        print(f"\nTo configure brands, run:")
        print(f"  python3 configure_brands.py --config {config_file}")
        
    except Exception as e:
        logger.error(f"Brand discovery failed: {e}")
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
