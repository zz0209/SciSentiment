# Project Progress Summary (SciSentiment)

This file is a lightweight “keep track of progress” note for the project: what was tested, what decisions were made, what data was collected, and what analysis has been completed.

---

## Current Status (as of 2025-12)

- **Primary data source**: **Google Play Store reviews**
- **Target app**: **ChatGPT** (`com.openai.chatgpt`)
- **Dataset collected**: **20,000 reviews** saved to `data/`
- **EDA**: Completed via `scripts/eda.py` (headline stats only; detailed outputs are printed by the script)

---

## Milestones / Timeline

### Phase 0 — Multi-platform feasibility tests (web review sites)

Goal: test whether we can reliably extract review text + star ratings at scale using lightweight scraping.

- **Amazon**: blocked by CAPTCHA / bot detection (not suitable for MVP)
- **Yelp**: blocked by 403 / bot detection (not suitable for MVP)
- **Trustpilot**: successful small-scale extraction (HTTP + BeautifulSoup works)
- **Reddit**: unsuitable for supervised learning labels (no star ratings); API setup also had verification friction

Artifacts:
- Scripts: `explore/amazon_test.py`, `explore/yelp_test.py`, `explore/trustpilot_test.py`
- Sample output: `results/trustpilot_reviews_test.json`

Decision (end of Phase 0): direct web scraping is high-maintenance; shift focus to **app-store review sources** with more stable access patterns.

---

### Phase 1 — App store review sources (selected)

We tested two app-store channels and kept both implementations:

- **Google Play** (primary): via `google_play_scraper` (stable, scalable, labeled with 1–5 stars)
- **Apple App Store** (secondary): via Apple RSS JSON endpoints (simple, but capped by RSS paging limits)

Feasibility artifacts (small batches):
- Google Play (ChatGPT): `results/google_play_reviews_ChatGPT_20251210_214037.json` (+ `.csv`)
- Apple App Store (ChatGPT): `results/apple_store_reviews_ChatGPT_20251210_213927.json` (+ `.csv`)
- Scripts: `explore/test_google_play.py`, `explore/test_apple_store.py`

Decision (Phase 1): proceed with **Google Play + ChatGPT** as the main dataset for the sentiment pipeline.

---

### Phase 2 — Dataset collection (Google Play / ChatGPT)

Implementation:
- Collector script: `scripts/ChatGPT.py`
- Output files:
  - `data/chatgpt_reviews.json`
  - `data/chatgpt_reviews.csv`

Collected dataset (high-level):
- **20,000** reviews (English / US configuration)
- Includes: `reviewId`, `userName`, `content`, `score`, `thumbsUpCount`, `at`, `appVersion`

---

### Phase 3 — EDA (completed; minimal notes)

Script:
- `scripts/eda.py` (reads `data/chatgpt_reviews.json`)

Headline results (for sanity-checking only):
- **Rating distribution** is imbalanced (5★ largest; 1★ also substantial)
- **Time span** covers multiple years (broad temporal coverage)
- **Review text**: non-empty; typical lengths are usable for NLP modeling

