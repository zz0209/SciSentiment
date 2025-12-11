"""
test_apple_store.py
Apple App Store Review Scraper - Feasibility Test
"""

from apple_store_scraper import AppStore
import json
import csv
from datetime import datetime
import time

# ============================================================================
# Configuration
# ============================================================================

# Test with Instagram
COUNTRY = "us"
APP_NAME = "instagram"
APP_ID = "389801252"

TARGET_COUNT = 500
OUTPUT_DIR = "results"

# ============================================================================
# 1. Data Acquisition
# ============================================================================



# ============================================================================
# Main Execution
# ============================================================================

def fetch_reviews(country, app_name, app_id, count=500):
    """
    Fetch reviews and app info via API

    Returns:
        tuple: (app_info dict, list of review dictionary)
    """

    print(f"[INFO] Fetching reviews for: {app_name} (ID: {app_id})")

    try:
        #Create AppStore instance
        app = AppStore(country=country, app_name=app_name, app_id=app_id)

        # Fetch reviews
        print(f"[INFO] Requesting {count} reviews...")
        app.review(how_many = count)

        reviews_list = app.reviews

        print(f"[SUCCESS] Fetched {len(reviews_list)} reviews")

        app_info = {
            'app_name': app_name,
            'app_id': app_id,
            'country': country,
            'total_collected': len(reviews_list)
        }

        return app_info, reviews_list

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
    Extract and structure relevant fields from raw review data

    Returns:
        list of cleaned review dictionaries
    """

    cleaned_reviews = []

    for review in raw_reviews:
        try:
            cleaned = {
                'review_id': review.get('review_id', ''),
                'user_name': review.get('userName', 'Anonymous'),
                'rating': review.get('rating', None),
                'review_text': review.get('review', '').strip(),
                'title': review.get('title', '').strip(),
                'timestamp': review.get('date', None),
                'developer_response': review.get('developerResponse', {}).get('body', '') if review.get('developerResponse') else '',
                'developer_response_date': review.get('developerResponse', {}).get('modified', None) if review.get('developerResponse') else None
            }

            # Basic validation
            if cleaned['review_text']:
                cleaned_reviews.append(cleaned)
        except Exception as e:
            print(f"[WARNING] Error processing review: {e}")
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
    print(f"{'='*60}")

    total = len(reviews)

    # Field completeness
    has_rating = sum(1 for r in reviews if r['rating'] is not None)
    has_text = sum(1 for r in reviews if r['review_text'])
    has_title = sum(1 for r in reviews if r['title'])
    has_timestamp = sum(1 for r in reviews if r['timestamp'] is not None)
    has_dev_response = sum(1 for r in reviews if r['developer_response'])

    print(f"\nField Completeness:")
    print(f"  Rating:        {has_rating}/{total} ({has_rating/total*100:.1f}%)")
    print(f"  Review Text:   {has_text}/{total} ({has_text/total*100:.1f}%)")
    print(f"  Review Title:  {has_title}/{total} ({has_title/total*100:.1f}%)")
    print(f"  Timestamp:     {has_timestamp}/{total} ({has_timestamp/total*100:.1f}%)")
    print(f"  Developer Response: {has_dev_response}/{total} ({has_dev_response/total*100:.1f}%)")

    # Rating distribution
    rating_dist = {}
    for r in reviews:
        rating = r['rating']
        if rating:
            rating_dist[rating] = rating_dist.get(rating, 0) + 1

    print(f"\nRating Distribution: ")
    for rating in sorted(rating_dist.keys(), reverse=True):
        count = rating_dist[rating]
        bar = '█' * int(count / total * 50)
        print(f" {rating} STAR: {count:4d} ({count/total*100:5.1f}%) {bar}")

    # Text length stats
    text_lengths=[]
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
        json.dump(output, f, indent = 2, ensure_ascii = False, default = str)

    print(f"[SAVED] JSON: {filename}")

def save_to_csv(data, filename):
    """Save data to csv format"""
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
    print(f"SAMPLE REVIEWS (Showing {n} reviews...)")
    print(f"{'=' * 60}\n")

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
    print("SCRIPT START")
    import os

    print("\n" + "="*60)
    print("APPLE APP STORE - FEASIBILITY TEST")
    print("="*60 + "\n")

    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok = True)

    # Step 1 and 2: fetch APP info and reviews (combined in Apple's API)
    app_info, raw_reviews = fetch_reviews(COUNTRY, APP_NAME, APP_ID, TARGET_COUNT)
    if not raw_reviews:
        print("[ABORT] No reviews fetched")
        return

    # Step 3: Extract and clean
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

    # Final summary
    print("\n" + "="*60)
    print("TEST COMPLETE")
    print("="*60)
    print(f"✓ App: {app_info['app_name']}")
    print(f"✓ Reviews collected: {len(cleaned_reviews)}")
    print(f"✓ Output directory: {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()

