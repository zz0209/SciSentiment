"""
Yelp Review Scraper - Test Script
Purpose: Technical evaluation of Yelp as a data source for sentiment analysis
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

# Yelp business page for Sun Nong Dan
BASE_URL = "https://www.yelp.com/biz/sun-nong-dan-los-angeles-5"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Sec-Fetch-User': '?1',
    'Cache-Control': 'max-age=0',
    'Referer': 'https://www.yelp.com/',
    'DNT': '1',
}

def fetch_page(url, page_num=1):
    """
    Fetch a single page of reviews from Yelp
    """
    
    # Yelp pagination
    if page_num == 1:
        page_url = url
    else:
        start = (page_num - 1) * 10
        page_url = f"{url}?start={start}"
    
    print(f"Fetching page {page_num}...")
    print(f"URL: {page_url}")
    
    # 添加cookies
    cookies = {
        'bse': '599cc9391e2d46d8a592b5f7a818c63d',
        'hl': 'en_US',
        'datadome': 'KNbblphIdvaTq1XdnrBTQaWNDUSI1318SKVAllvH4yBFEpU86RRFRv32ZH4B5WBkuwoW_HSZs_E9APpFJjXGpxOkLo0NroffxVpX1bY01kC0pxNQE_jXZ8AFdcLYDcmS',
        'location': '%7B%22display%22%3A+%22Los+Angeles%2C+CA%22%7D',
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7',
        'Accept-Encoding': 'gzip, deflate, br, zstd',
        'Referer': 'https://www.yelp.com/',
        'sec-ch-ua': '"Chromium";v="142", "Google Chrome";v="142", "Not_A Brand";v="99"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'document',
        'sec-fetch-mode': 'navigate',
        'sec-fetch-site': 'same-origin',
        'sec-fetch-user': '?1',
        'upgrade-insecure-requests': '1',
        'cache-control': 'max-age=0',
    }
    
    try:
        time.sleep(3)
        response = requests.get(page_url, headers=headers, cookies=cookies, timeout=10)
        
        if response.status_code == 200:
            print(f"Successfully fetched page {page_num}")
            return BeautifulSoup(response.content, 'html.parser')
        else:
            print(f"xx Failed to fetch page {page_num}. Status code: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"xx Error fetching page {page_num}: {str(e)}")
        return None


def extract_rating_from_aria(rating_div):
    """
    Extract numerical rating from aria-label
    Example: "5 star rating" -> "5"
    """
    if not rating_div:
        return None
    
    aria_label = rating_div.get('aria-label', '')
    # Extract number using regex: "X star rating"
    match = re.search(r'(\d+(?:\.\d+)?)\s*star', aria_label)
    if match:
        return match.group(1)
    return None

def extract_review_data(review_section):
    """
    Extract data from a single Yelp review section
    Args:
        review_section: BeautifulSoup element containing one review
    Returns:
        Dictionary with review data
    """
    review_data = {}
    
    try:
        # Reviewer name - look for link with specific class
        name_link = review_section.find('a', class_='y-css-1x1e1r2')
        if name_link and 'user_details' in name_link.get('href', ''):
            review_data['reviewer_name'] = name_link.text.strip()
        else:
            review_data['reviewer_name'] = None
        
        # Location - find all spans with specific class, look for location-like text
        location_spans = review_section.find_all('span', class_='y-css-1gv6sa1')
        location = None
        for span in location_spans:
            text = span.text.strip()
            # Location usually contains comma or state abbreviations
            if ',' in text or any(state in text for state in ['CA', 'NY', 'TX']):
                location = text
                break
        review_data['location'] = location
        
        # Rating - from aria-label in div
        rating_div = review_section.find('div', {'aria-label': re.compile(r'star rating')})
        review_data['rating'] = extract_rating_from_aria(rating_div)
        
        # Date
        date_span = review_section.find('span', class_='y-css-nju7ub')
        review_data['date'] = date_span.text.strip() if date_span else None
        
        # Review text - in specific comment class
        text_elem = review_section.find('p', class_='comment__09f24__D0cxf')
        if text_elem:
            # Get the raw span inside
            raw_span = text_elem.find('span', class_='raw__09f24__T4Ezm')
            review_data['review_text'] = raw_span.text.strip() if raw_span else None
        else:
            review_data['review_text'] = None
        
        # Number of photos (if available)
        photo_link = review_section.find('a', href=re.compile(r'/biz_photos/'))
        if photo_link:
            photo_text = photo_link.text.strip()
            # Extract number from "2 photos"
            match = re.search(r'(\d+)\s*photo', photo_text)
            review_data['photo_count'] = match.group(1) if match else None
        else:
            review_data['photo_count'] = None
        
    except Exception as e:
        print(f"Warning: Error extracting some fields from review: {str(e)}")
    
    return review_data

def scrape_reviews(num_pages=3):
    """
    Scrape reviews from multiple pages
    Args:
        num_pages: Number of pages to scrape (default 3 for testing, ~30 reviews)
    Returns:
        List of review dictionaries
    """
    all_reviews = []
    
    print(f"\n{'='*60}")
    print(f"Starting Yelp Review Scraper Test")
    print(f"Target: Sun Nong Dan (Los Angeles)")
    print(f"Pages to scrape: {num_pages}")
    print(f"{'='*60}\n")
    
    for page_num in range(1, num_pages + 1):
        soup = fetch_page(BASE_URL, page_num)
        
        if soup is None:
            print(f"Skipping page {page_num} due to fetch error")
            continue
        
        # Find all review sections
        # Look for the main review container
        review_sections = soup.find_all('div', class_='y-css-mhg9c5', recursive=True)
        
        # Filter to get actual review sections (those with rating divs)
        actual_reviews = []
        for section in review_sections:
            # Check if this section contains a rating
            if section.find('div', {'aria-label': re.compile(r'star rating')}):
                # And a review text
                if section.find('p', class_='comment__09f24__D0cxf'):
                    actual_reviews.append(section)
        
        if not actual_reviews:
            print(f"xx No reviews found on page {page_num}")
            # Debug: save HTML
            debug_file = f"debug_yelp_page_{page_num}.html"
            with open(debug_file, 'w', encoding='utf-8') as f:
                f.write(soup.prettify())
            print(f"DEBUG: Saved HTML to {debug_file} for inspection")
            continue
        
        print(f"Found {len(actual_reviews)} reviews on page {page_num}")
        
        # Extract data from each review
        for idx, review_section in enumerate(actual_reviews, 1):
            review_data = extract_review_data(review_section)
            all_reviews.append(review_data)
            print(f"  Extracted review {idx}/{len(actual_reviews)}")
        
        print(f" Completed page {page_num}\n")
    
    return all_reviews

def save_results(reviews, filename='yelp_reviews_test.json'):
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
        print(f"\n Saved {len(reviews)} reviews to {filepath}")
        return filepath
    except Exception as e:
        print(f"\nxx Error saving results: {str(e)}")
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
    print("YELP REVIEW SCRAPER - TECHNICAL TEST")
    print("="*60)
    
    # Scrape 3 pages for testing (approximately 30 reviews, 10 per page)
    reviews = scrape_reviews(num_pages=3)
    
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
        print("\nxx No reviews were extracted. Please check:")
    
    print(f"\n{'='*60}\n")

if __name__ == "__main__":
    main()
