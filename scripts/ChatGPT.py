from google_play_scraper import reviews, Sort
import json
import csv
from datetime import datetime
import os

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "../data")
os.makedirs(OUTPUT_DIR, exist_ok=True)


APP_ID = "com.openai.chatgpt"
TARGET_COUNT = 20_000

results, _ = reviews(
    APP_ID,
    lang='en',
    country='us',
    sort=Sort.MOST_RELEVANT,
    count=TARGET_COUNT
)

print(f"Collected {len(results)} reviews")

with open(os.path.join(OUTPUT_DIR, "chatgpt_reviews.json"), "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2, default=str)
    
fields = ["reviewId", "userName", "content", "score", "thumbsUpCount", "at", "appVersion"]
with open(os.path.join(OUTPUT_DIR, "chatgpt_reviews.csv"), "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(results)
    
print(f"Saved reviews to {OUTPUT_DIR}")