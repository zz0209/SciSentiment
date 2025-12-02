# Data Source Evaluation Summary

## Summary

I evaluated four platforms as potential data sources for the sentiment analysis project: Amazon, Trustpilot, Yelp, and Reddit. Based on hands-on technical testing, Trustpilot is recommended as the primary data source for Phase I due to its accessibility, data quality, and maintenance feasibility.

Key Finding: Trustpilot successfully provided 40 high-quality review records with 97.5% field completeness, while Amazon and Yelp encountered significant technical barriers (CAPTCHA and bot detection). Reddit was found unsuitable due to lack of structured ratings for supervised learning.

---

## Evaluation Methodology

For each platform, I:

1. Developed a Python-based scraping script using `requests` and `BeautifulSoup`
2. Attempted to extract 20-40 sample reviews
3. Analyzed HTML structure and anti-scraping measures
4. Assessed data completeness and quality
5. Evaluated against the four criteria: Accessibility, Data Richness, Relevance, and Maintenance

---

## Platform Evaluations

### 1. Amazon

**Status:** Not Accessible

#### Accessibility

* **API:** No public API available for customer reviews
* **Scraping Feasibility:** Low - Strong anti-bot measures triggered immediately
* **Technical Limitations:**
  * CAPTCHA challenges after 2-3 requests
  * Bot detection systems block standard HTTP requests
  * Would require: Selenium/Puppeteer, proxy rotation, or commercial scraping service (e.g., ScrapingBee)
* **Policy Limitations:** Terms of Service prohibit automated scraping

#### Data Richness

(Based on HTML inspection before blocking)

* Review text: Available
* Star rating (1-5): Available
* Date: Available
* Verified purchase status: Available
* Reviewer name: Available
* Helpful votes: Available

#### Relevance

* **High relevance** - Product reviews with clear sentiment indicators
* Large volume available (tested product had 13,972 reviews)
* Well-suited for sentiment analysis if accessible

#### Maintenance and Scalability

* **High maintenance cost**
* Requires advanced tooling (headless browsers, anti-detection measures)
* Frequent updates to bypass evolving anti-scraping measures
* Not sustainable for production pipeline without significant investment

**Verdict:** Not recommended for MVP. Consider for future iterations if official API becomes available or with commercial scraping solution.

---

### 2. Trustpilot

**Status:** Successful

#### Accessibility

* **API:** No public API required - standard HTTP requests work
* **Scraping Feasibility:** High - Successfully extracted 40 reviews across 2 pages
* **Technical Limitations:** None encountered
* **Policy Limitations:** Standard robots.txt compliance required

**Technical Implementation:**

* Clean HTML structure with stable `data-testid` attributes
* Simple pagination mechanism (`?page=2`, `?page=3`)
* No authentication or cookies required

#### Data Richness

Successfully extracted fields (97.5% completeness):

* Review text: 39/40 (97.5%)
* Star rating (1-5): 40/40 (100%)
* Review title: 40/40 (100%)
* Date (ISO format): 40/40 (100%)
* Reviewer name: 40/40 (100%)
* Country: 40/40 (100%)
* Verified badge: Variable
* Review ID: 40/40 (100%)

**Sample Record:**

```json
{
  "reviewer_name": "James Brewster",
  "country": "GB",
  "rating": "1",
  "title": "Dishonest company with an outstanding level of incompetence",
  "review_text": "After my order being delayed, lost and never delivered...",
  "date": "2025-11-28T21:37:31.000Z",
  "date_display": "34 minutes ago",
  "review_id": "6929f9fbe078ed458fae14c0"
}
```

#### Relevance

* **Excellent alignment** with sentiment analysis goals
* Reviews include both ratings (for labels) and detailed text (for features)
* Covers multiple companies/products (including Amazon itself - 36K+ reviews)
* Natural language expressions of customer sentiment

#### Maintenance and Scalability

* **Low maintenance** - Simple scraping approach with minimal dependencies
* **Highly scalable** - Can easily expand to multiple companies/products
* **Stable structure** - Uses semantic HTML attributes unlikely to change frequently
* **Modular code** - 90% of scraping framework reusable across data sources

**Verdict:** RECOMMENDED as primary data source. Provides optimal balance of accessibility, data quality, and sustainability.

---

### 3. Yelp

**Status:** Not Accessible

#### Accessibility

* **API:** Fusion API available but requires approval and has rate limits
* **Scraping Feasibility:** Low - Encountered 403 Forbidden errors
* **Technical Limitations:**
  * Strong bot detection (similar to Amazon)
  * Requires cookies and session management
  * Inconsistent blocking (page 2 succeeded but returned encoded/corrupted data)
* **Policy Limitations:** Terms of Service restrict automated access

**Verdict:** Not recommended. Similar accessibility issues to Amazon without clear advantages over Trustpilot.

---

### 4. Reddit

**Status:**

Reddit requires using their official API to access post and comment data, which necessitates creating an application on their developer platform. During the app registration process, I encountered repeated human verification (CAPTCHA) failures that prevented successful setup, despite multiple attempts using different browsers and incognito mode.

Additionally, even if registration had succeeded, Reddit lacks structured star ratings - posts only have upvote/downvote scores, which are not suitable as sentiment labels for supervised learning.

## Summary

| Platform         | Accessibility | Data Quality | Sentiment Labels | Maintenance | Recommendation |
| -------------------- | ---------------- | ------------ | ---------------- | ----------- | --------------- |
| Trustpilot | High             | 97.5%        | Yes (1-5 stars)  | Low         | RECOMMENDED     |
| Amazon               | CAPTCHA    | N/A          | Yes (1-5 stars)  | High        |  |
| Yelp                 | 403 errors    | N/A          | Yes (1-5 stars)  | High        |  |
| Reddit               |            | Good         | No               | Medium      |                |

---

## Technical Approach: Modular Scraping Framework

Developed a reusable scraping architecture that can be adapted to different platforms:

**Core Components:**

1. `fetch_page()` - HTTP request handling with delays and headers
2. `extract_review_data()` - Platform-specific parsing logic
3. `scrape_reviews()` - Multi-page orchestration
4. `save_results()` - JSON serialization
5. `data quality checks()` - Field completeness validation

**Platform Customization Required:**

* URL and pagination logic (~10 lines)
* CSS selectors (~15 lines)
* Rating extraction method (~5 lines)

**Code Reusability:** 90% of framework identical across platforms

This modular design enables rapid integration of additional data sources as needed.

---

## Recommendation

**Primary Data Source:** Trustpilot

**Rationale:**

1. **Accessibility:** No technical barriers; simple HTTP requests sufficient
2. **Data Quality:** 97.5% field completeness; clean, structured data
3. **Volume:** Sufficient scale (e.g., 36K+ reviews for Amazon on Trustpilot)
4. **Relevance:** Perfect alignment with sentiment analysis goals (ratings + text)
5. **Sustainability:** Low maintenance overhead; stable HTML structure

**Secondary Consideration:**
Amazon reviews are actually available on Trustpilot (36,000+ reviews), allowing us to analyze Amazon-related sentiment without the technical challenges of scraping Amazon.com directly.

---

## Test Results

**Files Generated:**

* `trustpilot_reviews_test.json` - 40 successfully extracted reviews
* `amazon_test.py` - Test script (blocked by CAPTCHA)
* `trustpilot_test.py` - Test script (successful)
* `yelp_test.py` - Test script (blocked by 403)

**Sample Extraction Time:**

* Trustpilot: ~8 seconds for 40 reviews (2 pages)
* Rate: ~5 reviews/second with 2-second delays

**Estimated Scale:**

* 1,000 reviews: ~3-4 minutes
* 10,000 reviews: ~30-40 minutes
* Respectful delays maintained throughout
