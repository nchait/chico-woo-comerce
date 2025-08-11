#!/usr/bin/env python3
"""
CSV-Configurable Door Hardware USA Product Scraper
Reads brand configuration from CSV file for easy editing in Excel/Google Sheets
"""

import requests
import csv
import time
import re
import pandas as pd
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import List, Dict, Set
import logging
import argparse

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CSVConfigurableScraper:
    def __init__(self, config_file: str = 'brands_config.csv'):
        self.base_url = "https://doorhardwareusa.com"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.visited_urls: Set[str] = set()
        self.products: List[Dict[str, str]] = []
        
        # Load configuration from CSV
        self.config_file = config_file
        self.brands_df = self.load_csv_config()
        self.enabled_brands = self.get_enabled_brands()
        
        # Default settings
        self.delay = 1.0
        self.max_retries = 3
        self.timeout = 30
        self.output_filename = 'doorhardware_products.csv'
        
    def load_csv_config(self) -> pd.DataFrame:
        """Load brand configuration from CSV file"""
        try:
            df = pd.read_csv(self.config_file)
            
            # Validate required columns
            required_columns = ['Brand Name', 'URL', 'Enabled', 'Description']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                raise ValueError(f"Missing required columns: {missing_columns}")
            
            # Convert Enabled column to boolean
            df['Enabled'] = df['Enabled'].astype(str).str.upper().isin(['TRUE', '1', 'YES', 'Y'])
            
            logger.info(f"Loaded {len(df)} brands from {self.config_file}")
            return df
            
        except FileNotFoundError:
            logger.error(f"Configuration file {self.config_file} not found!")
            raise
        except Exception as e:
            logger.error(f"Error loading CSV configuration: {e}")
            raise
    
    def get_enabled_brands(self) -> Dict[str, str]:
        """Get dictionary of enabled brands from CSV"""
        enabled_df = self.brands_df[self.brands_df['Enabled'] == True]
        enabled_brands = dict(zip(enabled_df['Brand Name'], enabled_df['URL']))
        logger.info(f"Found {len(enabled_brands)} enabled brands")
        return enabled_brands
    
    def list_all_brands(self):
        """Print all brands with their status"""
        print("\n=== Brand Configuration ===")
        for idx, row in self.brands_df.iterrows():
            status = "✅ ENABLED" if row['Enabled'] else "❌ DISABLED"
            print(f"{status} {row['Brand Name']}")
            print(f"    {row['Description']}")
        
        enabled_count = len(self.enabled_brands)
        total_count = len(self.brands_df)
        print(f"\n📊 Summary: {enabled_count} enabled out of {total_count} total brands")
        
        if enabled_count == 0:
            print("\n⚠️  No brands are enabled!")
            print(f"   Edit {self.config_file} and set 'Enabled' to TRUE for brands you want to scrape")
    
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
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            if '/landing/' in href or '/list/' in href:
                full_url = urljoin(self.base_url, href)
                links.append(full_url)
        
        return links
    
    def extract_product_links(self, soup: BeautifulSoup) -> List[str]:
        """Extract individual product links from a listing page"""
        links = []
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            if '/cart/product/' in href:
                full_url = urljoin(self.base_url, href)
                links.append(full_url)
        
        return links
    
    def extract_product_info(self, soup: BeautifulSoup, url: str, brand_name: str) -> Dict[str, str]:
        """Extract product information from a product detail page"""
        product = {
            'Product Title': '',
            'Price': '',
            'SKU ID': '',
            'Brand': brand_name,
            'URL': url
        }
        
        try:
            # Extract product title
            title_selectors = ['h1', '.product-title', 'title']
            
            for selector in title_selectors:
                title_elem = soup.select_one(selector)
                if title_elem:
                    title_text = title_elem.get_text(strip=True)
                    # Clean up title - remove brand name if it's at the beginning
                    if brand_name and title_text.startswith(brand_name):
                        title_text = title_text[len(brand_name):].strip(' -')
                    product['Product Title'] = title_text
                    break
            
            # Extract price - look for various price patterns
            price_patterns = [
                r'starting at\s*\$[\d,]+\.?\d*',
                r'\$[\d,]+\.?\d*',
                r'Price:\s*\$[\d,]+\.?\d*',
                r'List Price:\s*\$[\d,]+\.?\d*'
            ]
            
            page_text = soup.get_text()
            
            for pattern in price_patterns:
                price_match = re.search(pattern, page_text, re.IGNORECASE)
                if price_match:
                    dollar_match = re.search(r'\$[\d,]+\.?\d*', price_match.group())
                    if dollar_match:
                        product['Price'] = dollar_match.group()
                        break
            
            # Extract SKU from URL or page content
            url_parts = url.split('/')
            for i, part in enumerate(url_parts):
                if 'product' in part and i + 3 < len(url_parts):
                    import urllib.parse
                    potential_sku = urllib.parse.unquote(url_parts[i + 3])
                    product['SKU ID'] = potential_sku
                    break
            
            # Also look for SKU in page content
            if not product['SKU ID']:
                text_content = soup.get_text()
                sku_patterns = [
                    r'[A-Z]\d+/[A-Z]\d+',
                    r'[A-Z]\d+',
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
        
        category_links = self.extract_category_links(brand_soup)
        logger.info(f"Found {len(category_links)} categories for {brand_name}")
        
        for category_url in category_links:
            logger.info(f"Processing category: {category_url}")
            category_soup = self.get_page(category_url)
            
            if not category_soup:
                continue
            
            product_links = self.extract_product_links(category_soup)
            
            if product_links:
                logger.info(f"Found {len(product_links)} products in category")
                for product_url in product_links:
                    product_soup = self.get_page(product_url)
                    if product_soup:
                        product_info = self.extract_product_info(product_soup, product_url, brand_name)
                        if product_info['Product Title'] or product_info['Price']:
                            self.products.append(product_info)
                            logger.info(f"Extracted: {product_info['Product Title'][:50]}...")
            else:
                # Check subcategories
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
                                    product_info = self.extract_product_info(product_soup, product_url, brand_name)
                                    if product_info['Product Title'] or product_info['Price']:
                                        self.products.append(product_info)
                                        logger.info(f"Extracted: {product_info['Product Title'][:50]}...")
    
    def scrape_enabled_brands(self):
        """Main scraping function for enabled brands only"""
        if not self.enabled_brands:
            logger.warning("No brands are enabled in the configuration!")
            print(f"\n⚠️  No brands are enabled!")
            print(f"   Edit {self.config_file} and set 'Enabled' to TRUE for brands you want to scrape")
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
                csv_product = {
                    'Product Title': product.get('Product Title', ''),
                    'Price': product.get('Price', ''),
                    'SKU ID': product.get('SKU ID', ''),
                    'Brand': product.get('Brand', '')
                }
                writer.writerow(csv_product)
        
        logger.info(f"CSV file saved: {filename}")

def main():
    parser = argparse.ArgumentParser(description='Scrape Door Hardware USA products using CSV configuration')
    parser.add_argument('--config', default='brands_config.csv', help='CSV configuration file path')
    parser.add_argument('--list-brands', action='store_true', help='List all brands and their status')
    parser.add_argument('--output', help='Output CSV filename')
    
    args = parser.parse_args()
    
    try:
        scraper = CSVConfigurableScraper(args.config)
        
        if args.list_brands:
            scraper.list_all_brands()
            return
        
        scraper.scrape_enabled_brands()
        
        if scraper.products:
            output_file = args.output if args.output else scraper.output_filename
            scraper.save_to_csv(output_file)
            
            print(f"\n✅ Scraping completed!")
            print(f"📊 Total products extracted: {len(scraper.products)}")
            print(f"💾 Results saved to: {output_file}")
            print(f"🏷️  Brands scraped: {', '.join(scraper.enabled_brands.keys())}")
        else:
            print(f"\n⚠️  No products were extracted. Check that brands are enabled in {args.config}")
        
    except KeyboardInterrupt:
        logger.info("Scraping interrupted by user")
        if 'scraper' in locals() and scraper.products:
            partial_filename = 'doorhardware_products_partial.csv'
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
