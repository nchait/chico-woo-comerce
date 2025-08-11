#!/usr/bin/env python3
"""
Comprehensive Brand Discovery Tool
Discovers ALL brands from doorhardwareusa.com by exploring multiple sources
"""

import requests
import json
import re
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, unquote
from typing import Set, Dict
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ComprehensiveBrandDiscoverer:
    def __init__(self):
        self.base_url = "https://doorhardwareusa.com"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.brands: Dict[str, Dict] = {}
        self.visited_urls: Set[str] = set()
        self.manufacturer_urls: Set[str] = set()
    
    def get_page(self, url: str) -> BeautifulSoup:
        """Fetch and parse a webpage with rate limiting"""
        try:
            if url in self.visited_urls:
                return None
            
            self.visited_urls.add(url)
            logger.info(f"Fetching: {url}")
            
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            # Rate limiting
            time.sleep(1)
            
            return BeautifulSoup(response.content, 'html.parser')
            
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            return None
    
    def extract_brand_name_from_url(self, url: str) -> str:
        """Extract clean brand name from manufacturer URL"""
        parts = url.split('/')
        if 'manufacturers' in parts:
            idx = parts.index('manufacturers')
            if idx + 1 < len(parts):
                brand_encoded = parts[idx + 1]
                brand_name = unquote(brand_encoded).replace('+', ' ').strip(' +')
                return brand_name
        return ""
    
    def find_manufacturer_links(self, soup: BeautifulSoup) -> Set[str]:
        """Find all manufacturer links on a page"""
        links = set()
        if not soup:
            return links
            
        for link in soup.find_all('a', href=True):
            href = link['href']
            if '/manufacturers/' in href:
                full_url = urljoin(self.base_url, href)
                links.add(full_url)
        
        return links
    
    def discover_from_all_brands_page(self):
        """Discover brands from the main all-brands page"""
        logger.info("Discovering brands from all-brands page...")
        all_brands_url = f"{self.base_url}/all-brands.php"
        soup = self.get_page(all_brands_url)
        
        links = self.find_manufacturer_links(soup)
        self.manufacturer_urls.update(links)
        logger.info(f"Found {len(links)} manufacturer links from all-brands page")
    
    def discover_from_main_navigation(self):
        """Discover brands from main site navigation"""
        logger.info("Discovering brands from main navigation...")
        main_url = f"{self.base_url}/"
        soup = self.get_page(main_url)
        
        links = self.find_manufacturer_links(soup)
        new_links = links - self.manufacturer_urls
        self.manufacturer_urls.update(links)
        logger.info(f"Found {len(new_links)} additional manufacturer links from navigation")
    
    def discover_from_category_pages(self):
        """Discover brands by exploring category pages"""
        logger.info("Discovering brands from category pages...")
        
        category_urls = [
            f"{self.base_url}/landing/421/Door+Hardware",
            f"{self.base_url}/landing/429/Cabinet+Hardware", 
            f"{self.base_url}/landing/438/Kitchen+Bath",
            f"{self.base_url}/landing/439/Sinks",
            f"{self.base_url}/landing/437/Home+Hardware"
        ]
        
        for category_url in category_urls:
            soup = self.get_page(category_url)
            if soup:
                links = self.find_manufacturer_links(soup)
                new_links = links - self.manufacturer_urls
                self.manufacturer_urls.update(links)
                if new_links:
                    logger.info(f"Found {len(new_links)} new brands from {category_url}")
                
                # Also explore subcategory links
                self.explore_subcategories(soup)
    
    def explore_subcategories(self, soup: BeautifulSoup):
        """Explore subcategory pages for more brands"""
        if not soup:
            return
            
        # Look for landing page links that might contain more brands
        subcategory_links = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            if '/landing/' in href and href not in self.visited_urls:
                full_url = urljoin(self.base_url, href)
                subcategory_links.append(full_url)
        
        # Limit to avoid infinite recursion
        for url in subcategory_links[:20]:  # Limit to first 20 subcategories per page
            soup = self.get_page(url)
            if soup:
                links = self.find_manufacturer_links(soup)
                new_links = links - self.manufacturer_urls
                self.manufacturer_urls.update(links)
                if new_links:
                    logger.info(f"Found {len(new_links)} new brands from subcategory {url}")
    
    def discover_from_search_results(self):
        """Try to discover brands through search functionality"""
        logger.info("Discovering brands from search results...")
        
        # Try searching for common terms that might reveal more brands
        search_terms = ['hardware', 'door', 'cabinet', 'knob', 'handle', 'hinge', 'lock']
        
        for term in search_terms:
            search_url = f"{self.base_url}/search.php?search={term}"
            soup = self.get_page(search_url)
            if soup:
                links = self.find_manufacturer_links(soup)
                new_links = links - self.manufacturer_urls
                self.manufacturer_urls.update(links)
                if new_links:
                    logger.info(f"Found {len(new_links)} new brands from search '{term}'")
    
    def discover_from_product_pages(self):
        """Discover brands by examining product URLs"""
        logger.info("Discovering brands from product pages...")
        
        # Get a sample of product pages to find brand patterns
        sample_urls = list(self.manufacturer_urls)[:10]  # Sample first 10 known brands
        
        for brand_url in sample_urls:
            soup = self.get_page(brand_url)
            if soup:
                # Look for product links
                product_links = []
                for link in soup.find_all('a', href=True):
                    href = link['href']
                    if '/cart/product/' in href:
                        full_url = urljoin(self.base_url, href)
                        product_links.append(full_url)
                
                # Examine a few product URLs to extract brand names
                for product_url in product_links[:5]:  # Sample 5 products per brand
                    # Extract brand from product URL structure
                    # URL format: /cart/product/ID/LIST_ID/BRAND/SKU/TITLE
                    parts = product_url.split('/')
                    if 'product' in parts:
                        try:
                            product_idx = parts.index('product')
                            if product_idx + 3 < len(parts):
                                brand_encoded = parts[product_idx + 3]
                                brand_name = unquote(brand_encoded).replace('+', ' ').strip()
                                
                                # Create manufacturer URL for this brand
                                manufacturer_url = f"{self.base_url}/manufacturers/{brand_encoded}"
                                if manufacturer_url not in self.manufacturer_urls:
                                    self.manufacturer_urls.add(manufacturer_url)
                                    logger.info(f"Discovered new brand from product URL: {brand_name}")
                        except (IndexError, ValueError):
                            continue
    
    def process_all_manufacturer_urls(self):
        """Process all discovered manufacturer URLs to create brand entries"""
        logger.info(f"Processing {len(self.manufacturer_urls)} manufacturer URLs...")
        
        for url in self.manufacturer_urls:
            brand_name = self.extract_brand_name_from_url(url)
            if brand_name and brand_name not in self.brands:
                self.brands[brand_name] = {
                    "url": url,
                    "enabled": False,
                    "description": f"{brand_name} hardware and accessories"
                }
    
    def enhance_brand_descriptions(self):
        """Enhance brand descriptions with specific information"""
        descriptions = {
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
            "Agave Ironworks by Acorn Mfg": "Barn door, gate, and iron hardware",
            "Hafele": "Cabinet and furniture hardware",
            "Nostalgic Warehouse": "Vintage-style door hardware",
            "Pemko": "Door seals and weatherstripping",
            "Atlas": "Cabinet hardware",
            "Topex Design": "Cabinet hardware",
            "Top Knobs": "Decorative cabinet knobs and pulls",
            "Sietto": "Decorative glass cabinet hardware",
            "RK International": "Cabinet hardware and accessories",
            "Richelieu": "Cabinet hardware and accessories",
            "Hickory Hardware": "Cabinet hardware and accessories",
            "Hardware International": "International hardware solutions",
            "Belwith-Keeler": "Cabinet hardware and decorative accessories"
        }
        
        for brand_name in self.brands:
            if brand_name in descriptions:
                self.brands[brand_name]["description"] = descriptions[brand_name]
    
    def discover_all_brands(self):
        """Main discovery method - finds ALL brands"""
        logger.info("Starting comprehensive brand discovery...")
        
        # Multiple discovery methods
        self.discover_from_all_brands_page()
        self.discover_from_main_navigation()
        self.discover_from_category_pages()
        self.discover_from_search_results()
        self.discover_from_product_pages()
        
        # Process all discovered URLs
        self.process_all_manufacturer_urls()
        
        # Enhance descriptions
        self.enhance_brand_descriptions()
        
        # Sort alphabetically
        self.brands = dict(sorted(self.brands.items()))
        
        logger.info(f"Comprehensive discovery complete! Found {len(self.brands)} total brands")
        return self.brands
    
    def save_config(self, filename: str = "comprehensive_brands_config.json"):
        """Save all discovered brands to configuration file"""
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
    
    def print_summary(self):
        """Print discovery summary"""
        print(f"\n=== Comprehensive Brand Discovery Results ===")
        print(f"Total manufacturer URLs found: {len(self.manufacturer_urls)}")
        print(f"Total unique brands: {len(self.brands)}")
        print(f"\nBrands discovered:")
        for i, brand_name in enumerate(self.brands.keys(), 1):
            print(f"{i:3d}. {brand_name}")

def main():
    discoverer = ComprehensiveBrandDiscoverer()
    
    try:
        brands = discoverer.discover_all_brands()
        discoverer.print_summary()
        
        config_file = discoverer.save_config()
        
        print(f"\n✅ Comprehensive brand discovery completed!")
        print(f"📊 Total brands found: {len(brands)}")
        print(f"💾 Configuration saved to: {config_file}")
        
        if len(brands) > 44:
            print(f"🎉 Found {len(brands) - 44} additional brands beyond the original 44!")
        
    except Exception as e:
        logger.error(f"Discovery failed: {e}")
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
