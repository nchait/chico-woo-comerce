#!/usr/bin/env python3
"""
Door Hardware USA Product Scraper
Extracts product information from doorhardwareusa.com
"""

import requests
import csv
import time
import re
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import List, Dict, Set
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DoorHardwareScraper:
    def __init__(self):
        self.base_url = "https://doorhardwareusa.com"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.visited_urls: Set[str] = set()
        self.products: List[Dict[str, str]] = []
        
    def get_page(self, url: str) -> BeautifulSoup:
        """Fetch and parse a webpage"""
        try:
            if url in self.visited_urls:
                return None
            
            self.visited_urls.add(url)
            logger.info(f"Fetching: {url}")
            
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            # Add delay to be respectful
            time.sleep(1)
            
            return BeautifulSoup(response.content, 'html.parser')
            
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            return None
    
    def extract_brands(self) -> List[str]:
        """Extract all brand URLs from the all-brands page"""
        brands_url = f"{self.base_url}/all-brands.php"
        soup = self.get_page(brands_url)
        
        if not soup:
            return []
        
        brand_links = []
        # Find all brand links
        for link in soup.find_all('a', href=True):
            href = link['href']
            if '/manufacturers/' in href:
                full_url = urljoin(self.base_url, href)
                brand_links.append(full_url)
        
        logger.info(f"Found {len(brand_links)} brands")
        return list(set(brand_links))  # Remove duplicates
    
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
            'URL': url
        }
        
        try:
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
                    # Clean up title
                    if 'Rocky Mountain Hardware' in title_text:
                        # Extract the part after "Rocky Mountain Hardware"
                        parts = title_text.split('Rocky Mountain Hardware')
                        if len(parts) > 1:
                            product['Product Title'] = parts[1].strip(' -')
                        else:
                            product['Product Title'] = title_text
                    else:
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

            # Also try specific selectors
            if not product['Price']:
                price_selectors = [
                    'h3',
                    '.price',
                    '[class*="price"]',
                    'strong'
                ]

                for selector in price_selectors:
                    price_elems = soup.select(selector)
                    for elem in price_elems:
                        text = elem.get_text(strip=True)
                        # Look for price pattern
                        price_match = re.search(r'\$[\d,]+\.?\d*', text)
                        if price_match:
                            product['Price'] = price_match.group()
                            break
                    if product['Price']:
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
    
    def scrape_all_products(self):
        """Main scraping function"""
        logger.info("Starting product scraping...")
        
        # Get all brands
        brands = self.extract_brands()
        
        for brand_url in brands:
            logger.info(f"Processing brand: {brand_url}")
            brand_soup = self.get_page(brand_url)
            
            if not brand_soup:
                continue
            
            # Get category links from brand page
            category_links = self.extract_category_links(brand_soup)
            
            for category_url in category_links:
                logger.info(f"Processing category: {category_url}")
                category_soup = self.get_page(category_url)
                
                if not category_soup:
                    continue
                
                # Check if this is a product listing page or needs further drilling
                product_links = self.extract_product_links(category_soup)
                
                if product_links:
                    # This is a product listing page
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
                                for product_url in sub_product_links:
                                    product_soup = self.get_page(product_url)
                                    if product_soup:
                                        product_info = self.extract_product_info(product_soup, product_url)
                                        if product_info['Product Title'] or product_info['Price']:
                                            self.products.append(product_info)
                                            logger.info(f"Extracted: {product_info['Product Title'][:50]}...")
    
    def save_to_csv(self, filename: str = 'doorhardware_products.csv'):
        """Save products to CSV file"""
        logger.info(f"Saving {len(self.products)} products to {filename}")
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['Product Title', 'Price', 'SKU ID']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for product in self.products:
                # Only write the main fields to CSV
                csv_product = {
                    'Product Title': product.get('Product Title', ''),
                    'Price': product.get('Price', ''),
                    'SKU ID': product.get('SKU ID', '')
                }
                writer.writerow(csv_product)
        
        logger.info(f"CSV file saved: {filename}")

def main():
    scraper = DoorHardwareScraper()
    
    try:
        scraper.scrape_all_products()
        scraper.save_to_csv()
        
        print(f"\nScraping completed!")
        print(f"Total products extracted: {len(scraper.products)}")
        print(f"Results saved to: doorhardware_products.csv")
        
    except KeyboardInterrupt:
        logger.info("Scraping interrupted by user")
        if scraper.products:
            scraper.save_to_csv('doorhardware_products_partial.csv')
            print(f"Partial results saved: {len(scraper.products)} products")
    
    except Exception as e:
        logger.error(f"Scraping failed: {e}")
        if scraper.products:
            scraper.save_to_csv('doorhardware_products_error.csv')

if __name__ == "__main__":
    main()
