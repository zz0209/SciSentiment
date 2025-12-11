"""
test_apple_store.py
Apple App Store Review Scraper - Feasibility Test
Direct RSS API implementation (no third-party packages)
"""

import requests
import json
import csv
from datetime import datetime

# ============================================================================
# Configuration
# ============================================================================

APP_ID = "6448311069"  # ChatGPT
APP_NAME = "ChatGPT"
COUNTRY = "us"
TARGET_COUNT = 500
OUTPUT_DIR = "results"

# ============================================================================
# 1. Data Acquisition
# ============================================================================

def fetch_reviews(app_id, app_name, country="us", max_reviews=500):
    """
    Fetch reviews from app store
    Args:
        app_id: Apple App Store ID
        country: Two-letter country code
        max_reviews: Maximum number of reviews to fetch
    
    Returns:
        tuple: (app_info dict, list of review dictionaries)
    """
    print(f"[INFO] Fetching reviews for {app_name}, ID: {app_id}")

    all_reviews = []

    # Apple RSS API allows up to 10 pages, 50 reviews per page
    max_pages = min(10, (max_reviews // 50) + 1)

    try:
        for page in range(1, max_pages + 1):
            url = f"https://itunes.apple.com/{country}/rss/customerreviews/page={page}/id={app_id}/sortby=mostrecent/json"
            print(f"[INFO] Fetching page {page}/{max_pages}...")
            response = requests.get(url, timeout=10)

            if response.status_code != 200:
                print(f"[WARNING] Page {page} returned status {response.status_code}")
                break

            data = response.json()

            # Extract reviews from feed
            entries = data.get('feed', {}).get('entry', [])

            if not entries:
                print(f"[INFO] No more reviews on page {page}")
                break

            all_reviews.extend(entries)
            print(f"[PROGRESS] Collected {len(all_reviews)} so far")

            if len(all_reviews) >= max_reviews:
                break

        # Trim to target count
        all_reviews = all_reviews[:max_reviews]

        print(f"[SUCCESS] Fetched {len(all_reviews)} reviews")

        # Extract app info from first page
        app_info = {
            'app_id': app_id,
            'country': country,
            'total_collected': len(all_reviews)
        }

        return app_info, all_reviews
    
    except Exception as e:
        print(f"[ERROR] Failed to fetch: {e}")
        import traceback
        traceback.print_exc()
        return None, []

# ============================================================================
# 2. Data Extraction & Cleaning
# ============================================================================

def extract_fields(raw_reviews):
    """
    Extract and structure relevant fields from Apple RSS feed format
    
    Returns:
        list of cleaned review dictionaries
    """
    print(f"\n[INFO] Extracting and cleaning fields...")

    cleaned_reviews = []

    for review in raw_reviews:
        try:
            # Apple RSS format uses nested 'label' keys
            cleaned = {
                'review_id': review.get('id', {}).get('label', ''),
                'user_name': review.get('author', {}).get('name', {}).get('label', 'Anonymous'),
                'rating': int(review.get('im:rating', {}).get('label', 0)),
                'review_text': review.get('content', {}).get('label', '').strip(),
                'title': review.get('title', {}).get('label', '').strip(),
                'timestamp': review.get('updated', {}).get('label', None),
                'app_version': review.get('im:version', {}).get('label', 'Unknown'),
                'developer_response': '',  # RSS feed doesn't include developer responses
                'developer_response_date': None
            }

            # Basic validation
            if cleaned['review_text'] and cleaned['rating'] > 0:
                cleaned_reviews.append(cleaned)

        except Exception as e:
            print(f"[WARNING] Error processing reviews: {e}")
            continue


    print(f"[SUCCESS] Extracted {len(cleaned_reviews)} valid reviews")
    return cleaned_reviews

# ============================================================================
# 3. Data Quality Assessment
# ============================================================================

def assess_data_quality(reviews):
    """
    Analyze data completeness and quality
    """

    print(f"\n{'='*60}")
    print("DATA QUALITY ASSESSMENT")
    print(f"{'='*60}\n")

    total = len(reviews)

    # Field completeness
    has_rating = sum(1 for r in reviews if r['rating'] is not None and r['rating'] > 0)
    has_text = sum(1 for r in reviews if r['review_text'])
    has_title = sum(1 for r in reviews if r['title'])
    has_timestamp = sum(1 for r in reviews if r['timestamp'] is not None)
    has_version = sum(1 for r in reviews if r['app_version'] != 'Unknown')
    has_dev_response = sum(1 for r in reviews if r['developer_response'])

    print(f"\nField Completeness:")
    print(f"  Rating:        {has_rating}/{total} ({has_rating/total*100:.1f}%)")
    print(f"  Review Text:   {has_text}/{total} ({has_text/total*100:.1f}%)")
    print(f"  Review Title:  {has_title}/{total} ({has_title/total*100:.1f}%)")
    print(f"  Timestamp:     {has_timestamp}/{total} ({has_timestamp/total*100:.1f}%)")
    print(f"  App Version:   {has_version}/{total} ({has_version/total*100:.1f}%)")
    print(f"  Developer Response: {has_dev_response}/{total} ({has_dev_response/total*100:.1f}%)")

    # Rating distribution
    rating_dist = {}
    for r in reviews:
        rating = r['rating']
        if rating:
            rating_dist[rating] = rating_dist.get(rating, 0) + 1

    print(f"\nRating Distribution:")
    for rating in sorted(rating_dist.keys(), reverse=True):
        count = rating_dist[rating]
        bar = '█' * int(count / total * 50)
        print(f"  {rating} STAR: {count:4d} ({count/total*100:5.1f}%) {bar}")


    # Text length stats
    text_lengths = []
    for r in reviews:
        full_text = (r['title'] + ' ' + r['review_text']).strip()
        text_lengths.append(len(full_text))

    avg_length = sum(text_lengths) / len(text_lengths) if text_lengths else 0

    print(f"\nReview Text Statistics (Title + Body):")
    print(f"  Average length: {avg_length:.0f} characters")
    print(f"  Min length:     {min(text_lengths) if text_lengths else 0}")
    print(f"  Max length:     {max(text_lengths) if text_lengths else 0}")
    
    print(f"\n{'='*60}\n")


# ============================================================================
# 4. Data Storage
# ============================================================================


def save_to_json(data, app_info, filename):
    """Save data to JSON format"""
    output = {
        'app_info': app_info,
        'collection_timestamp': datetime.now().isoformat(),
        'total_collected': len(data),
        'reviews': data
    }

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False, default=str)

    print(f"[SAVED] JSON: {filename}")


def save_to_csv(data, filename):
    """Save data to CSV format"""
    if not data:
        return

    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

    print(f"[SAVED] CSV: {filename}")

def show_sample_reviews(reviews, n=3):
    """Display sample reviews"""
    print(f"\n{'='*60}")
    print(f"SHOW SAMPLE REVIEWS (Showing {n} Reviews)")
    print(f"{'='*60}\n")

    for i, review in enumerate(reviews[:n], 1):
        print(f"--- Review {i} ---")
        print(f"Rating: {'★' * review['rating']}")
        print(f"Date: {review['timestamp']}")
        print(f"Title: {review['title']}")
        print(f"Text: {review['review_text'][:200]}{'...' if len(review['review_text']) > 200 else ''}")
        if review['developer_response']:
            print(f"Developer Response: {review['developer_response'][:100]}...")
        print()


# ============================================================================
# Main Execution
# ============================================================================

def main():
    """
    Main execution flow
    """
    import os

    print("\n" + "="*60)
    print("APPLE APP STORE - FEASIBILITY TEST")
    print("="*60 + "\n")

    #Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok = True)
    
    # Step 1 & 2: fetch reviews
    app_info, raw_reviews = fetch_reviews(APP_ID, APP_NAME, COUNTRY, TARGET_COUNT)
    if not raw_reviews:
        print("[ABORT] Did not fetch any reviews")
        return

    # Step 3: extract and clean
    cleaned_reviews = extract_fields(raw_reviews)

    # Step 4: Assess quality
    assess_data_quality(cleaned_reviews)

    # Step 5: Show samples
    show_sample_reviews(cleaned_reviews, n=3)

    # Step 6: Save outputs
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    save_to_json(
        cleaned_reviews,
        app_info,
        f"{OUTPUT_DIR}/apple_store_reviews_{APP_NAME}_{timestamp}.json"
    )
    save_to_csv(
        cleaned_reviews,
        f"{OUTPUT_DIR}/apple_store_reviews_{APP_NAME}_{timestamp}.csv"
    )

    # Final Summary
    print("\n" + "="*60)
    print("TEST COMPLETE")
    print("="*60)
    print(f"App ID: {app_info['app_id']}")
    print(f"Reviews collected: {len(cleaned_reviews)}")
    print(f"Output directory: {OUTPUT_DIR}/")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()