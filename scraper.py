import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
from fake_useragent import UserAgent
from urllib.parse import urljoin, urlparse
import re

class ReviewScraper:
    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.Session()
        self.ua = UserAgent()
        self.reviews_data = []
        
    def _get_random_headers(self):
        return {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
    
    def _random_delay(self, min_delay=1, max_delay=3):
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)
    
    def scrape_amazon_reviews(self, product_url, max_pages=10):
        """
        Scrape Amazon reviews for a given product
        """
        print(f"Scraping reviews from: {product_url}")
        
        for page in range(1, max_pages + 1):
            try:
                # Amazon review page URL pattern
                review_url = f"{product_url}/reviewerType=allReviews&pageNumber={page}"
                
                headers = self._get_random_headers()
                response = self.session.get(review_url, headers=headers)
                
                if response.status_code != 200:
                    print(f"Failed to fetch page {page}: Status {response.status_code}")
                    break
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find review elements (Amazon-specific selectors)
                review_elements = soup.find_all('div', {'data-hook': 'review'})
                
                if not review_elements:
                    print(f"No reviews found on page {page}")
                    break
                
                for review in review_elements:
                    try:
                        # Extract review text
                        review_text_elem = review.find('span', {'data-hook': 'review-body'})
                        review_text = review_text_elem.get_text(strip=True) if review_text_elem else "No text"
                        
                        # Extract rating
                        rating_elem = review.find('i', {'data-hook': 'review-star-rating'})
                        if rating_elem:
                            rating_text = rating_elem.get_text(strip=True)
                            # Extract number from rating text (e.g., "4.0 out of 5 stars")
                            rating_match = re.search(r'(\d+\.?\d*)', rating_text)
                            rating = float(rating_match.group(1)) if rating_match else 0.0
                        else:
                            rating = 0.0
                        
                        # Extract date
                        date_elem = review.find('span', {'data-hook': 'review-date'})
                        date = date_elem.get_text(strip=True) if date_elem else "Unknown date"
                        
                        # Extract reviewer name
                        reviewer_elem = review.find('div', {'data-hook': 'genome-widget'})
                        reviewer = reviewer_elem.get_text(strip=True) if reviewer_elem else "Anonymous"
                        
                        self.reviews_data.append({
                            'review_text': review_text,
                            'raw_rating': rating,
                            'date': date,
                            'reviewer': reviewer,
                            'page': page
                        })
                        
                    except Exception as e:
                        print(f"Error parsing review: {e}")
                        continue
                
                print(f"Scraped {len(review_elements)} reviews from page {page}")
                self._random_delay()
                
            except Exception as e:
                print(f"Error scraping page {page}: {e}")
                break
        
        return pd.DataFrame(self.reviews_data)
    
    def scrape_generic_ecommerce(self, product_url, max_pages=10, 
                                review_selector='.review', 
                                text_selector='.review-text',
                                rating_selector='.rating',
                                date_selector='.date'):
        """
        Generic scraper for other e-commerce sites
        """
        print(f"Scraping reviews from: {product_url}")
        
        for page in range(1, max_pages + 1):
            try:
                # Try to add page parameter to URL
                if '?' in product_url:
                    page_url = f"{product_url}&page={page}"
                else:
                    page_url = f"{product_url}?page={page}"
                
                headers = self._get_random_headers()
                response = self.session.get(page_url, headers=headers)
                
                if response.status_code != 200:
                    print(f"Failed to fetch page {page}: Status {response.status_code}")
                    break
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find review elements using generic selectors
                review_elements = soup.select(review_selector)
                
                if not review_elements:
                    print(f"No reviews found on page {page}")
                    break
                
                for review in review_elements:
                    try:
                        # Extract review text
                        text_elem = review.select_one(text_selector)
                        review_text = text_elem.get_text(strip=True) if text_elem else "No text"
                        
                        # Extract rating
                        rating_elem = review.select_one(rating_selector)
                        rating_text = rating_elem.get_text(strip=True) if rating_elem else "0"
                        rating_match = re.search(r'(\d+\.?\d*)', rating_text)
                        rating = float(rating_match.group(1)) if rating_match else 0.0
                        
                        # Extract date
                        date_elem = review.select_one(date_selector)
                        date = date_elem.get_text(strip=True) if date_elem else "Unknown date"
                        
                        self.reviews_data.append({
                            'review_text': review_text,
                            'raw_rating': rating,
                            'date': date,
                            'reviewer': 'Anonymous',
                            'page': page
                        })
                        
                    except Exception as e:
                        print(f"Error parsing review: {e}")
                        continue
                
                print(f"Scraped {len(review_elements)} reviews from page {page}")
                self._random_delay()
                
            except Exception as e:
                print(f"Error scraping page {page}: {e}")
                break
        
        return pd.DataFrame(self.reviews_data)