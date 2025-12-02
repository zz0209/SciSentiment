"""
Trustpilot Review Scraper - Test Script
Purpose: Technical evaluation of Trustpilot as a data source for sentiment analysis
Author: Shawn (Sciencia AI Internship)
Date: 2025-11-28

Safety measures:
- Respectful delays between requests
- User-Agent header to identify as browser
- Limited to small sample for testing only
"""

import requests
from bs4 import BeautifulSoup
import time
import json
import os
import re

# Trustpilot reviews page for Amazon
BASE_URL = "https://www.trustpilot.com/review/www.amazon.com"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Cache-Control': 'max-age=0',
}

def fetch_page(url, page_num=1):
    """
    Fetch a single page of reviews from Trustpilot
    Args:
        url: Base URL for reviews
        page_num: Page number to fetch
    Returns:
        BeautifulSoup object or None if failed
    """
    
    # Trustpilot pagination: page 1 is the base URL, page 2+ adds ?page=N
    if page_num == 1:
        page_url = url
    else:
        page_url = f"{url}?page={page_num}"
    
    print(f"Fetching page {page_num}...")
    print(f"URL: {page_url}")
    
    try:
        time.sleep(2)  # Respectful delay
        response = requests.get(page_url, headers=HEADERS, timeout=10)
        
        if response.status_code == 200:
            print(f"✓ Successfully fetched page {page_num}")
            return BeautifulSoup(response.content, 'html.parser')
        else:
            print(f"✗ Failed to fetch page {page_num}. Status code: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"✗ Error fetching page {page_num}: {str(e)}")
        return None

def extract_rating_from_alt(img_tag):
    """
    Extract numerical rating from image alt text
    Example: "Rated 5 out of 5 stars" -> "5"
    """
    if not img_tag or not img_tag.get('alt'):
        return None
    
    alt_text = img_tag.get('alt')
    # Extract number using regex: "Rated X out of 5 stars"
    match = re.search(r'Rated (\d+) out of', alt_text)
    if match:
        return match.group(1)
    return None

def extract_review_data(review_div):
    """
    Extract data from a single Trustpilot review container
    Args:
        review_div: BeautifulSoup div element containing one review
    Returns:
        Dictionary with review data
    """
    review_data = {}
    
    try:
        # Reviewer name
        name_elem = review_div.find('span', {'data-consumer-name-typography': 'true'})
        review_data['reviewer_name'] = name_elem.text.strip() if name_elem else None
        
        # Country
        country_elem = review_div.find('span', {'data-consumer-country-typography': 'true'})
        review_data['country'] = country_elem.text.strip() if country_elem else None
        
        # Rating (from star image alt text)
        rating_img = review_div.find('img', class_='CDS_StarRating_starRating__614d2e')
        review_data['rating'] = extract_rating_from_alt(rating_img)
        
        # Review title
        title_elem = review_div.find('h2', {'data-service-review-title-typography': 'true'})
        review_data['title'] = title_elem.text.strip() if title_elem else None
        
        # Review text
        text_elem = review_div.find('p', {'data-service-review-text-typography': 'true'})
        review_data['review_text'] = text_elem.text.strip() if text_elem else None
        
        # Date
        date_elem = review_div.find('time', {'data-service-review-date-time-ago': 'true'})
        if date_elem:
            # Get both the datetime attribute and the display text
            review_data['date'] = date_elem.get('datetime', None)
            review_data['date_display'] = date_elem.text.strip()
        else:
            review_data['date'] = None
            review_data['date_display'] = None
        
        # Review ID (from link if available)
        title_link = review_div.find('a', {'data-review-title-typography': 'true'})
        if title_link and title_link.get('href'):
            # Extract ID from URL like "/reviews/6929f9fbe078ed458fae14c0"
            href = title_link.get('href')
            review_id = href.split('/')[-1] if '/' in href else None
            review_data['review_id'] = review_id
        else:
            review_data['review_id'] = None
        
    except Exception as e:
        print(f"Warning: Error extracting some fields from review: {str(e)}")
    
    return review_data

def scrape_reviews(num_pages=2):
    """
    Scrape reviews from multiple pages
    Args:
        num_pages: Number of pages to scrape (default 2 for testing)
    Returns:
        List of review dictionaries
    """
    all_reviews = []
    
    print(f"\n{'='*60}")
    print(f"Starting Trustpilot Review Scraper Test")
    print(f"Target: Amazon reviews on Trustpilot")
    print(f"Pages to scrape: {num_pages}")
    print(f"{'='*60}\n")
    
    for page_num in range(1, num_pages + 1):
        soup = fetch_page(BASE_URL, page_num)
        
        if soup is None:
            print(f"Skipping page {page_num} due to fetch error")
            continue
        
        # Find all review containers
        review_divs = soup.find_all('div', {'data-testid': 'service-review-card-v2'})
        
        if not review_divs:
            print(f"✗ No reviews found on page {page_num}")
            # Debug: save HTML
            debug_file = f"debug_trustpilot_page_{page_num}.html"
            with open(debug_file, 'w', encoding='utf-8') as f:
                f.write(soup.prettify())
            print(f"DEBUG: Saved HTML to {debug_file} for inspection")
            continue
        
        print(f"Found {len(review_divs)} reviews on page {page_num}")
        
        # Extract data from each review
        for idx, review_div in enumerate(review_divs, 1):
            review_data = extract_review_data(review_div)
            all_reviews.append(review_data)
            print(f"  Extracted review {idx}/{len(review_divs)}")
        
        print(f"✓ Completed page {page_num}\n")
    
    return all_reviews

def save_results(reviews, filename='trustpilot_reviews_test.json'):
    """
    Save scraped reviews to JSON file
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    results_dir = os.path.join(script_dir, 'results')
    os.makedirs(results_dir, exist_ok=True)
    filepath = os.path.join(results_dir, filename)
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(reviews, f, indent=2, ensure_ascii=False)
        print(f"\n✓ Saved {len(reviews)} reviews to {filepath}")
        return filepath
    except Exception as e:
        print(f"\n✗ Error saving results: {str(e)}")
        return None

def print_sample_review(reviews):
    """
    Print a sample review to verify data quality
    """
    if not reviews:
        print("\nNo reviews to display")
        return
    
    print(f"\n{'='*60}")
    print("SAMPLE REVIEW (First Review)")
    print(f"{'='*60}")
    
    sample = reviews[0]
    for key, value in sample.items():
        print(f"{key:20s}: {value}")
    print(f"{'='*60}\n")

def main():
    """
    Main execution function
    """
    print("\n" + "="*60)
    print("TRUSTPILOT REVIEW SCRAPER - TECHNICAL TEST")
    print("="*60)
    
    # Scrape 2 pages for testing (approximately 20 reviews)
    reviews = scrape_reviews(num_pages=2)
    
    # Print summary
    print(f"\n{'='*60}")
    print(f"SCRAPING COMPLETE")
    print(f"{'='*60}")
    print(f"Total reviews extracted: {len(reviews)}")
    
    if reviews:
        # Print sample
        print_sample_review(reviews)
        
        # Save to file
        save_results(reviews)
        
        # Print data quality metrics
        print(f"\n{'='*60}")
        print("DATA QUALITY CHECK")
        print(f"{'='*60}")
        
        fields_to_check = ['reviewer_name', 'rating', 'review_text', 'date']
        for field in fields_to_check:
            count = sum(1 for r in reviews if r.get(field))
            percentage = (count / len(reviews)) * 100
            print(f"{field:20s}: {count}/{len(reviews)} ({percentage:.1f}%)")
    else:
        print("\n✗ No reviews were extracted. Please check:")
        print("  1. Is the URL correct?")
        print("  2. Are you connected to internet?")
        print("  3. Did Trustpilot block the request?")
    
    print(f"\n{'='*60}\n")

if __name__ == "__main__":
    main()
