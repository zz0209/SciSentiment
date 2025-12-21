import json
import os
from datetime import datetime
from collections import Counter

DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/chatgpt_reviews.json")

with open(DATA_PATH, "r", encoding="utf-8") as f:
    reviews = json.load(f)
    
print("="*60)
print("BASIC INFO")
print("="*60)
print(f"Total reviews:{len(reviews)}")

# Field completeness
fields = ["reviewId", "userName", "content", "score", "thumbsUpCount", "at", "appVersion"]
print("\nField Completeness")
for field in fields:
    present = sum(1 for r in reviews if r.get(field) not in ["None", "", "Unknown", "unknown"])
    print(f"    {field}: {present}/{len(reviews)} ({present/len(reviews)*100:.1f}%)")
    
    
# Rating distribution
print("\n" + "="*60)
print("RATING DISTRIBUTION")
print("="*60)
ratings = [r["score"] for r in reviews if r.get("score")]
rating_counts = Counter(ratings)
for star in sorted(rating_counts.keys(), reverse = True):
    count = rating_counts[star]
    pct = count/len(ratings)*100
    bar = "█" * int(pct/2)
    print(f"    {star} star: {count:5d} ({pct:5.1f}%) {bar}")
    
# Text length
print("\n" + "=" * 60)
print("TEXT LENGTH")
print("=" * 60)
lengths = [len(r.get("content", "")) for r in reviews]
non_empty = [l for l in lengths if l>0]
print(f"    Empty reviews: {lengths.count(0)}")
print(f"    Min length: {min(non_empty) if non_empty else 0}")
print(f"    Max length: {max(non_empty) if non_empty else 0}")
print(f"    Average lengths: {sum(non_empty)/len(non_empty):.1f}" if non_empty else "Average lengths: N/A")


# Lengths buckets
buckets = {"<10":0,"10-20":0, "20-50":0, "50-100":0, "100-200":0, "200-500":0, ">500":0}
for l in non_empty:
    if l < 10: buckets["<10"] += 1
    elif l < 20: buckets["10-20"] += 1
    elif l < 50: buckets["20-50"] += 1
    elif l < 100: buckets["50-100"] += 1
    elif l < 200: buckets["100-200"] += 1
    elif l < 500: buckets["200-500"] += 1
    else: buckets[">500"] += 1
print("\nLength Distributions:")
for bucket, count in buckets.items():
    pct = count / len(non_empty) * 100 if non_empty else 0
    print(f"    {bucket:>7} chars: {count:5d} ({pct:5.1f}%)")
    
    
# Temporal patterns
print("\n" + "="*60)
print("TEMPORAL PATTERNS")
print("="*60)
dates=[]
for r in reviews:
    if r.get("at"):
        try:
            dt = datetime.fromisoformat(r["at"].replace("Z", "+00:00")) if isinstance(r.get("at"), str) else r.get("at")
            dates.append(dt)
        except:
            pass
        
if dates:
    dates_sorted = sorted(dates)
    print(f"    Earliest: {dates_sorted[0]}")
    print(f"    Latest: {dates_sorted[-1]}")
    print(f"    Span of dates: {(dates_sorted[-1] - dates_sorted[0]).days} days")
    
    # Monthly distribution
    months = Counter(d.strftime("%Y-%m") for d in dates)
    print("\nReviews by Month:")
    for month, count in sorted(months.items(), reverse=True):
        print(f"    {month}: {count}")


# Version Analysis
print("\n"+"="*60)
print("VERSION ANALYSIS")
print("=" * 60)
versions = [r.get("appVersion") for r in reviews if r.get("appVersion") and r.get("appVersion") != "Unknown"]
version_counts = Counter(versions)
print(f"    Unique versions: {len(version_counts)}")
print(f"    Missing version: {len(reviews) - len(versions)}")

print("\nVersion Counts:")
for version, count in version_counts.items():
    print(f"    {version}:{count:5d}")
    
    
# Outliers
print("\n" + "="*60)
print("OUTLIERS")
print("="*60)
thumbs = [r.get("thumbsUpCount", 0) for r in reviews]
print(f"    Max thumbsUpCount: {max(thumbs)}")
print(f"    Reviews with 100+ thumbs: {sum(1 for t in thumbs if t >= 100)}")

very_short = sum(1 for l in non_empty if l < 10)
very_long = sum(1 for l in non_empty if l > 1_000)
print(f"    Very short (<10 chars): {very_short}")
print(f"    Very long (>1000 chars): {very_long}")



# Rating vs Text Length
print("\n" + "="*60)
print("RATING VS TEXT LENGTH")
print("="*60)
for star in [5,4,3,2,1]:
    lengths = [len(r.get("content", "")) for r in reviews if r.get("score") == star]
    avg = sum(lengths) / len(lengths) if lengths else 0
    print(f"    {star} star: avg {avg:.1f} chars")
    
# Monthly Rating Trend
print("\n" + "="*60)
print("MONTHLY RATING TREND")
print("="*60)
monthly_ratings = {}
for r in reviews:
    if r.get("at"):
        try:
            dt = datetime.fromisoformat(r["at"].replace("Z", "+00:00")) if isinstance(r["at"], str) else r["at"]
            month = dt.strftime("%Y-%m")
            if month not in monthly_ratings:
                monthly_ratings[month] = []
            monthly_ratings[month].append(r.get("score", 0))
        except:
            pass
        
for month in sorted(monthly_ratings.keys()):
    ratings = monthly_ratings[month]
    avg = sum(ratings) / len(ratings)
    print(f"    {month}: {avg:.2f} avg ({len(ratings)} reviews)")

print("\n"+"="*60)
print("EDA COMPLETE")
print("="*60)