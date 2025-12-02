"""
Amazon Review Scraper - Test Script
Purpose: Technical evaluation of Amazon as a data source for sentiment analysis
Author: Shawn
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

BASE_URL = "https://www.amazon.com/product-reviews/0062457713/ref=cm_cr_dp_d_show_all_btm?ie=UTF8&reviewerType=all_reviews"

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
    Fetch a single page of reviews
    Args:
        url: Base URL for reviews
        page_num: Page number to fetch
    Returns:
        BeautifulSoup object or None if failed
    """

    if page_num == 1:
        page_url = url  # 第1页使用原始URL
    else:
        # 第2页及以后，替换ref参数并添加pageNumber
        page_url = url.replace("ref=cm_cr_dp_d_show_all_btm", "ref=cm_cr_arp_d_paging_btm_next_2")
        page_url = f"{page_url}&pageNumber={page_num}"

    print(f"fetching page {page_num}...")
    print(f"URL: {page_url}")

    try:
        time.sleep(3)
        response = requests.get(page_url, headers=HEADERS, timeout=10)

        if response.status_code == 200: #success = 200
            print(f"Successfully fetched page {page_num}")
            return BeautifulSoup(response.content, 'html.parser')
        else:
            print(f"Failed to fetch page {page_num}. Status code: {response.status_code}")
            return None

    except Exception as e:
        print(f"Error fetching page {page_num}: {str(e)}")
        return None

def extract_review_data(review_div):
    """
    Extract data from a single review container
    Args: 
        review_div: BeautifulSoup div element containing one review
    Returns:
        Dictionary with review data
    """

    review_data = {}

    try:
        # reviewer name
        name_elem = review_div.find('span', {'class': 'a-profile-name'})
        review_data['reviewer_name'] = name_elem.text.strip() if name_elem else None

        # ratings
        rating_elem = review_div.find('i', {'data-hook': 'review-star-rating'})
        if rating_elem:
            rating_text = rating_elem.find('span', {'class': 'a-icon-alt'})
            review_data['rating'] = rating_text.text.strip() if rating_text else None
        else:
            review_data['rating'] = None

        # Review title
        title_elem = review_div.find('a', {'data-hook': 'review-title'})
        if title_elem:
            title_span = title_elem.find('span', recursive=False)
            review_data['title'] = title_span.text.strip() if title_span else None
        else:
            review_data['title'] = None

        # Review date
        date_elem = review_div.find('span', {'data-hook': 'review-date'})
        review_data['date'] = date_elem.text.strip() if date_elem else None

        # Verified purchase
        verified_elem = review_div.find('span', {'data-hook': 'avp-badge'})
        review_data['verified_purchase'] = verified_elem.text.strip() if verified_elem else None

        # review body
        body_elem = review_div.find('span', {'data-hook': 'review-body'})
        if body_elem:
            body_span = body_elem.find('span')
            review_data['review_text'] = body_span.text.strip() if body_span else None
        else:
            review_data['review_text'] = None

        # helpful upvote
        helpful_elem = review_div.find('span', {'data-hook': 'helpful-vote-statement'})
        review_data['helpful_votes'] = helpful_elem.text.strip() if helpful_elem else None

        # review ID
        review_id = review_div.get('id', '')
        review_data['review_id'] = review_id.replace('customer_review-', '') if review_id else None


    except Exception as e:
        print(f"Error extracting some fields from review: {str(e)}")

    return review_data

def scrape_reviews(num_pages = 2):
    """
    Scrape reviews from multiple pages
    Args:
        num_pages: Number of pages to scrapt (default 2 for testing)
    Returns:
        list of review disctionaries
    """

    all_reviews = []

    print(f"\n{'='*60}")
    print(f"Starting Amazon Review Scraper Test")
    print(f"Target: The Subtle Art of Not Giving a F*ck")
    print(f"Pages to scrape: {num_pages}")
    print(f"{'='*60}\n")

    for page_num in range(1, num_pages + 1):
        soup = fetch_page(BASE_URL, page_num)

        if soup is None:
            print(f"Skipping page {page_num} due to fetch error (fetch_page returns None)")
            continue

        review_divs = soup.find_all('div', {'data-hook': 'review'})

        if not review_divs:
            print(f"xxx No reviews found on page {page_num}")
            # DEBUG: Save HTML to file for inspection
            debug_file = f"debug_page_{page_num}.html"
            with open(debug_file, 'w', encoding='utf-8') as f:
                f.write(soup.prettify())
            print(f"DEBUG: Saved HTML to {debug_file} for inspection")
            continue

        print(f"Found {len(review_divs)} reviews on page {page_num}")

        for idx, review_div in enumerate(review_divs, 1):
            review_data = extract_review_data(review_div)
            all_reviews.append(review_data)
            print(f"  Extracted review {idx}/{len(review_divs)}")

        print(f"Completed pagte {page_num}\n")

    return all_reviews


def save_results(reviews, filename='amazon_review_test.json'):
    """
    Save scraped reviews to JSON
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    results_dir = os.path.join(script_dir, 'results')
    os.makedirs(results_dir, exist_ok = True)
    filepath = os.path.join(results_dir, filename)

    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(reviews, f, indent=2, ensure_ascii = False)
        print(f"\n Saved {len(reviews)} reviews to {filepath}")
        return filepath
    except Exception as e:
        print(f"\n xxx Error saving results: {str(e)}")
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
    Main assembly
    """
    print("\n" + "="*60)
    print("AMAZON REVIEW SCRAPER - TECHNICAL TEST")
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
        print("\nxx No reviews were extracted. Please check:")
    
    print(f"\n{'='*60}\n")

if __name__ == "__main__":
    main()