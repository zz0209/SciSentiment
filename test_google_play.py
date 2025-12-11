"""
test_google_play.py
Google Play Store Review Scraper - Feasibility Test
Collects 300-500 reviews to evaluate data quality
"""

from google_play_scraper import app, reviews, Sort
import json
import csv
from datetime import datetime
import time

# ============================================================================
# Configuration
# ============================================================================

# Test with Instagram
# APP_ID = "com.instagram.android"
# APP_ID = "com.google.android.apps.docs"
APP_ID = "com.openai.chatgpt"
APP_NAME = "ChatGPT"
TARGET_COUNT = 500
OUTPUT_DIR = "results"

# ============================================================================
# 1. Data Acquisition
# ============================================================================

def fetch_app_info(app_id):
    """
    Fetch basic app information
    Returns: dict with app metadata
    """
    print(f"[INFO] Fetching app info for: {app_id}")

    try:
        app_info = app(app_id)
        print(f"[SUCCESS] App found: {app_info['title']}")
        print(f"           Rating: {app_info['score']}")
        print(f"           Reviews: {app_info['reviews']}")
        return app_info
    except Exception as e:
        print(f"[ERROR] Failed to fetch app info: {e}")
        return None

def fetch_reviews(app_id, count=500):
    """
    Fetch reviews from Google Play Store
    
    Args:
        app_id: Google Play app identifier
        count: Number of reviews to fetch
    
    Returns:
        list of review dictionaries
    """
    print(f"\n[INFO]Fetching {count} reviews...")

    all_reviews = []
    continuation_token = None

    try:
        while len(all_reviews) < count:
            # Fetch batch of reviews (max 200 per request)
            result, continuation_token = reviews(
                app_id,
                lang='en',
                country='us',
                sort=Sort.NEWEST,
                count=min(200, count - len(all_reviews)),
                continuation_token=continuation_token
            )


            all_reviews.extend(result)
            print(f"[PROGRESS] Collected {len(all_reviews)}/{count} reviews]")

            if not continuation_token:
                print(f"[INFO] No more review available. Total: {len(all_reviews)}")
                break

            time.sleep(1)

        print(f"[SUCCESS] Collected {len(all_reviews)} reviews")
        return all_reviews
    except Exception as e:
        print(f"[ERROR] Failed to fetch reviews: {e}")
        return all_reviews

# ============================================================================
# 2. Data Extraction & Cleaning
# ============================================================================

def extract_fields(raw_reviews):
    """
    Extract and structure relevant fields from raw review data
    
    Returns:
        list of cleaned review dictionaries
    """
    print(f"\n [INFO] Extracting and cleaning fields...")

    cleaned_reviews = []
    for review in raw_reviews:
        try:
            cleaned = {
                'review_id': review.get('reviewId', ''),
                'user_name': review.get('userName', 'Anonymous'),
                'rating': review.get('score', None),
                'review_text': review.get('content', '').strip(),
                'timestamp': review.get('at', None),
                'helpful_count': review.get('thumbsUpCount', 0),
                'reply_text': review.get('replyContent', ''),
                'reply_timestamp': review.get('repliedAt', None),
                'app_version': review.get('reviewCreatedVersion', 'Unknown')
            }

            # Basic validation
            if cleaned['review_text']: # Keep only reviews with text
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
    has_timestamp = sum(1 for r in reviews if r['timestamp'] is not None)
    has_version = sum(1 for r in reviews if r['app_version'] != 'Unknown')
    has_reply = sum(1 for r in reviews if r['reply_text'])

    print(f"\nField Completeness:")
    print(f"  Rating:        {has_rating}/{total} ({has_rating/total*100:.1f}%)")
    print(f"  Review Text:   {has_text}/{total} ({has_text/total*100:.1f}%)")
    print(f"  Timestamp:     {has_timestamp}/{total} ({has_timestamp/total*100:.1f}%)")
    print(f"  App Version:   {has_version}/{total} ({has_version/total*100:.1f}%)")
    print(f"  Developer Reply: {has_reply}/{total} ({has_reply/total*100:.1f}%)")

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
        print(f"  {rating}★: {count:4d} ({count/total*100:5.1f}%) {bar}")

    # Text length stats
    text_lengths = [len(r['review_text']) for r in reviews if r['review_text']]
    avg_length = sum(text_lengths) / len(text_lengths) if text_lengths else 0

    print(f"\nReview Text Statistics:")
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
        'app_info': {
            'app_id': app_info.get('appId', ''),
            'title': app_info.get('title', ''),
            'developer': app_info.get('developer', ''),
            'category': app_info.get('genre', ''),
            'rating': app_info.get('score', None),
            'total_reviews': app_info.get('reviews', None)
        },
        'collection_timestamp': datetime.now().isoformat(),
        'total_collected': len(data),
        'reviews': data
    }

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False, default=str)

    print(f"[SAVED] JSON: {filename}")

def save_to_csv(data, filename):
    """Save data to csv format"""
    if not data: return

    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

    print(f"[SAVED] CSV: {filename}")

def show_sample_reviews(reviews, n=3):
    """Display sample reviews for quick inspection"""
    print(f"\n{'='*60}")
    print(f"SAMPLE REVIEWS (showing {n} examples)")
    print(f"{'='*60}\n")

    for i, review in enumerate(reviews[:n], 1):
        print(f"--- Review {i} ---")
        print(f"Rating: {'★' * review['rating']}")
        print(f"Date: {review['timestamp']}")
        print(f"Version: {review['app_version']}")
        print(f"Text: {review['review_text'][:200]}{'...' if len(review['review_text']) > 200 else ''}")
        if review['reply_text']:
            print(f"Developer Reply: {review['reply_text'][:100]}...")
        print()



def main():
    """
    Main execution flow
    """
    import os

    os.makedirs(OUTPUT_DIR, exist_ok = True)

    # Step 1: Fetch app info
    app_info = fetch_app_info(APP_ID)
    if not app_info:
        print("[ABORT] Cannot proceed without app info")
        return

    # Step 2: Fetch reviews
    raw_reviews = fetch_reviews(APP_ID, TARGET_COUNT)
    if not raw_reviews:
        print("[ABORT] No reviews collected")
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
        f"{OUTPUT_DIR}/google_play_reviews_{APP_NAME}_{timestamp}.json"
    )
    save_to_csv(
        cleaned_reviews,
        f"{OUTPUT_DIR}/google_play_reviews_{APP_NAME}_{timestamp}.csv"
    )
    print("\n" + "="*60)
    print("TEST COMPLETE")
    print("="*60)
    print(f"App: {app_info['title']}")
    print(f"Reviews collected: {len(cleaned_reviews)}")
    print(f"Output directory: {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
