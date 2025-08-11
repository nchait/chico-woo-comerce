#!/usr/bin/env python3
"""
Configurable Door Hardware USA Product Scraper
Extracts product information from doorhardwareusa.com based on brand configuration
"""

import requests
import csv
import time
import re
import json
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import List, Dict, Set
import logging
import argparse

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ConfigurableDoorHardwareScraper:
    def __init__(self, config_file: str = 'complete_brands_config.json'):
        self.base_url = "https://doorhardwareusa.com"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.visited_urls: Set[str] = set()
        self.products: List[Dict[str, str]] = []
        
        # Load configuration
        self.config = self.load_config(config_file)
        self.enabled_brands = self.get_enabled_brands()
        
        # Settings from config
        settings = self.config.get('scraper_settings', {})
        self.delay = settings.get('delay_between_requests', 1.0)
        self.max_retries = settings.get('max_retries', 3)
        self.timeout = settings.get('timeout', 30)
        self.output_filename = settings.get('output_filename', 'doorhardware_products.csv')
        
    def load_config(self, config_file: str) -> dict:
        """Load configuration from JSON file"""
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.error(f"Configuration file {config_file} not found!")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in configuration file: {e}")
            raise
    
    def get_enabled_brands(self) -> Dict[str, str]:
        """Get list of enabled brands from configuration"""
        enabled = {}
        for brand_name, brand_info in self.config['brands'].items():
            if brand_info.get('enabled', False):
                enabled[brand_name] = brand_info['url']
        return enabled
    
    def list_available_brands(self):
        """Print all available brands and their status"""
        print("\n=== Available Brands ===")
        for brand_name, brand_info in self.config['brands'].items():
            status = "✅ ENABLED" if brand_info.get('enabled', False) else "❌ DISABLED"
            description = brand_info.get('description', 'No description')
            print(f"{status} {brand_name}")
            print(f"    {description}")
        print(f"\nTotal brands: {len(self.config['brands'])}")
        print(f"Enabled brands: {len(self.enabled_brands)}")
        
    def get_page(self, url: str) -> BeautifulSoup:
        """Fetch and parse a webpage with retry logic"""
        for attempt in range(self.max_retries):
            try:
                if url in self.visited_urls:
                    return None
                
                self.visited_urls.add(url)
                logger.info(f"Fetching: {url}")
                
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                
                # Add delay to be respectful
                time.sleep(self.delay)
                
                return BeautifulSoup(response.content, 'html.parser')
                
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    logger.error(f"Failed to fetch {url} after {self.max_retries} attempts")
                    return None
    
    def extract_category_links(self, soup: BeautifulSoup) -> List[str]:
        """Extract category/subcategory links from a page"""
        links = []
        
        # Look for landing page links
        for link in soup.find_all('a', href=True):
            href = link['href']
            if '/landing/' in href or '/list/' in href:
                full_url = urljoin(self.base_url, href)
                links.append(full_url)
        
        return links
    
    def extract_product_links(self, soup: BeautifulSoup) -> List[str]:
        """Extract individual product links from a listing page"""
        links = []
        
        # Look for product detail links (cart/product URLs)
        for link in soup.find_all('a', href=True):
            href = link['href']
            if '/cart/product/' in href:
                full_url = urljoin(self.base_url, href)
                links.append(full_url)
        
        return links
    
    def extract_product_info(self, soup: BeautifulSoup, url: str) -> Dict[str, str]:
        """Extract product information from a product detail page"""
        product = {
            'Product Title': '',
            'Price': '',
            'SKU ID': '',
            'Brand': '',
            'URL': url
        }
        
        try:
            # Extract brand from URL
            url_parts = url.split('/')
            for i, part in enumerate(url_parts):
                if 'product' in part and i + 2 < len(url_parts):
                    import urllib.parse
                    brand = urllib.parse.unquote(url_parts[i + 2])
                    product['Brand'] = brand.replace('+', ' ')
                    break
            
            # Extract product title
            title_selectors = [
                'h1',
                '.product-title',
                'title'
            ]
            
            for selector in title_selectors:
                title_elem = soup.select_one(selector)
                if title_elem:
                    title_text = title_elem.get_text(strip=True)
                    # Clean up title - remove brand name if it's at the beginning
                    if product['Brand'] and title_text.startswith(product['Brand']):
                        title_text = title_text[len(product['Brand']):].strip(' -')
                    product['Product Title'] = title_text
                    break
            
            # Extract price - look for "starting at" pattern and other price indicators
            price_patterns = [
                r'starting at\s*\$[\d,]+\.?\d*',
                r'\$[\d,]+\.?\d*',
                r'Price:\s*\$[\d,]+\.?\d*',
                r'List Price:\s*\$[\d,]+\.?\d*'
            ]
            
            # Get all text content to search for price patterns
            page_text = soup.get_text()
            
            for pattern in price_patterns:
                price_match = re.search(pattern, page_text, re.IGNORECASE)
                if price_match:
                    # Extract just the dollar amount
                    dollar_match = re.search(r'\$[\d,]+\.?\d*', price_match.group())
                    if dollar_match:
                        product['Price'] = dollar_match.group()
                        break
            
            # Extract SKU from URL or page content
            # SKU is often in the URL path
            url_parts = url.split('/')
            for i, part in enumerate(url_parts):
                if 'product' in part and i + 3 < len(url_parts):
                    # The SKU is typically the 3rd part after 'product'
                    potential_sku = url_parts[i + 3]
                    # Decode URL encoding
                    import urllib.parse
                    potential_sku = urllib.parse.unquote(potential_sku)
                    product['SKU ID'] = potential_sku
                    break
            
            # Also look for SKU in page content
            if not product['SKU ID']:
                # Look for patterns like "E701/E701" or similar
                text_content = soup.get_text()
                sku_patterns = [
                    r'[A-Z]\d+/[A-Z]\d+',  # E701/E701
                    r'[A-Z]\d+',           # E701
                    r'Model:\s*([A-Z0-9/-]+)',
                    r'SKU:\s*([A-Z0-9/-]+)',
                    r'Part #:\s*([A-Z0-9/-]+)'
                ]
                
                for pattern in sku_patterns:
                    match = re.search(pattern, text_content)
                    if match:
                        product['SKU ID'] = match.group(1) if match.groups() else match.group()
                        break
            
        except Exception as e:
            logger.error(f"Error extracting product info from {url}: {e}")
        
        return product
    
    def scrape_brand(self, brand_name: str, brand_url: str):
        """Scrape all products for a specific brand"""
        logger.info(f"Starting to scrape brand: {brand_name}")
        brand_soup = self.get_page(brand_url)
        
        if not brand_soup:
            logger.error(f"Failed to load brand page for {brand_name}")
            return
        
        # Get category links from brand page
        category_links = self.extract_category_links(brand_soup)
        logger.info(f"Found {len(category_links)} categories for {brand_name}")
        
        for category_url in category_links:
            logger.info(f"Processing category: {category_url}")
            category_soup = self.get_page(category_url)
            
            if not category_soup:
                continue
            
            # Check if this is a product listing page or needs further drilling
            product_links = self.extract_product_links(category_soup)
            
            if product_links:
                # This is a product listing page
                logger.info(f"Found {len(product_links)} products in category")
                for product_url in product_links:
                    product_soup = self.get_page(product_url)
                    if product_soup:
                        product_info = self.extract_product_info(product_soup, product_url)
                        if product_info['Product Title'] or product_info['Price']:
                            self.products.append(product_info)
                            logger.info(f"Extracted: {product_info['Product Title'][:50]}...")
            else:
                # This might be a category page with subcategories
                subcategory_links = self.extract_category_links(category_soup)
                for subcat_url in subcategory_links:
                    if subcat_url not in self.visited_urls:
                        subcat_soup = self.get_page(subcat_url)
                        if subcat_soup:
                            sub_product_links = self.extract_product_links(subcat_soup)
                            logger.info(f"Found {len(sub_product_links)} products in subcategory")
                            for product_url in sub_product_links:
                                product_soup = self.get_page(product_url)
                                if product_soup:
                                    product_info = self.extract_product_info(product_soup, product_url)
                                    if product_info['Product Title'] or product_info['Price']:
                                        self.products.append(product_info)
                                        logger.info(f"Extracted: {product_info['Product Title'][:50]}...")
    
    def scrape_enabled_brands(self):
        """Main scraping function for enabled brands only"""
        if not self.enabled_brands:
            logger.warning("No brands are enabled in the configuration!")
            print("\nNo brands are enabled. Please edit brands_config.json to enable the brands you want to scrape.")
            return
        
        logger.info(f"Starting to scrape {len(self.enabled_brands)} enabled brands...")
        
        for brand_name, brand_url in self.enabled_brands.items():
            try:
                self.scrape_brand(brand_name, brand_url)
                logger.info(f"Completed scraping {brand_name}. Total products so far: {len(self.products)}")
            except Exception as e:
                logger.error(f"Error scraping brand {brand_name}: {e}")
                continue
    
    def save_to_csv(self, filename: str = None):
        """Save products to CSV file"""
        if filename is None:
            filename = self.output_filename
            
        logger.info(f"Saving {len(self.products)} products to {filename}")
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['Product Title', 'Price', 'SKU ID', 'Brand']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for product in self.products:
                # Only write the main fields to CSV
                csv_product = {
                    'Product Title': product.get('Product Title', ''),
                    'Price': product.get('Price', ''),
                    'SKU ID': product.get('SKU ID', ''),
                    'Brand': product.get('Brand', '')
                }
                writer.writerow(csv_product)
        
        logger.info(f"CSV file saved: {filename}")

def main():
    parser = argparse.ArgumentParser(description='Scrape Door Hardware USA products')
    parser.add_argument('--config', default='complete_brands_config.json', help='Configuration file path')
    parser.add_argument('--list-brands', action='store_true', help='List all available brands')
    parser.add_argument('--output', help='Output CSV filename (overrides config)')
    
    args = parser.parse_args()
    
    try:
        scraper = ConfigurableDoorHardwareScraper(args.config)
        
        if args.list_brands:
            scraper.list_available_brands()
            return
        
        scraper.scrape_enabled_brands()
        
        output_file = args.output if args.output else scraper.output_filename
        scraper.save_to_csv(output_file)
        
        print(f"\n✅ Scraping completed!")
        print(f"📊 Total products extracted: {len(scraper.products)}")
        print(f"💾 Results saved to: {output_file}")
        print(f"🏷️  Brands scraped: {', '.join(scraper.enabled_brands.keys())}")
        
    except KeyboardInterrupt:
        logger.info("Scraping interrupted by user")
        if 'scraper' in locals() and scraper.products:
            partial_filename = output_file.replace('.csv', '_partial.csv') if 'output_file' in locals() else 'doorhardware_products_partial.csv'
            scraper.save_to_csv(partial_filename)
            print(f"Partial results saved: {len(scraper.products)} products in {partial_filename}")
    
    except Exception as e:
        logger.error(f"Scraping failed: {e}")
        if 'scraper' in locals() and scraper.products:
            error_filename = 'doorhardware_products_error.csv'
            scraper.save_to_csv(error_filename)
            print(f"Error occurred, but saved {len(scraper.products)} products to {error_filename}")

if __name__ == "__main__":
    main()
