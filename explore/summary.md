# 项目进度与数据源评估总结（更新至 2025-12-21）

## 当前项目进度（你现在已经完成了什么）

目前项目已从“平台可行性调研”推进到“可复现的数据采集 + 初步EDA”。核心产出包括：

- **Google Play（ChatGPT）已落盘 20,000 条评论数据**：`data/chatgpt_reviews.json` / `data/chatgpt_reviews.csv`
- **Apple App Store（ChatGPT）与 Google Play（ChatGPT/Instagram/Google Drive）可行性脚本与样本结果**：`explore/test_apple_store.py`、`explore/test_google_play.py`，对应输出在 `results/`
- **EDA 脚本已完成并可复跑**：`scripts/eda.py`（针对 `data/chatgpt_reviews.json`）

### 里程碑状态

- **数据采集（可复现）**：已完成（Google Play 20k；Apple/Google Play 样本）
- **数据质量评估（EDA）**：已完成（见下方关键指标）
- **建模/标注/训练**：未开始（建议下一步落地）

---

## 现有数据资产（Data Assets Inventory）

### 1) Google Play — ChatGPT（主数据集）

- **路径**：`data/chatgpt_reviews.json` / `data/chatgpt_reviews.csv`
- **来源方式**：`scripts/ChatGPT.py` 调用 `google_play_scraper.reviews(...)`
- **规模**：20,000 条（`TARGET_COUNT = 20_000`）
- **字段**（`scripts/eda.py` 统计字段）：`reviewId`, `userName`, `content`, `score`, `thumbsUpCount`, `at`, `appVersion`

#### EDA 关键指标（来自 `scripts/eda.py` 控制台输出）

- **总量**：20,000
- **字段完整性**：7/7 字段均 **100%**（`reviewId/userName/content/score/thumbsUpCount/at/appVersion`）
- **评分分布**：
  - 5★：9,120（45.6%）
  - 4★：3,088（15.4%）
  - 3★：1,993（10.0%）
  - 2★：1,458（7.3%）
  - 1★：4,341（21.7%）
- **文本长度（content）**：
  - 空文本：0
  - 平均长度：230 字符；最短 25；最长 613
  - 分布：20–50（2.2%），50–100（19.4%），100–200（29.8%），200–500（47.4%），>500（1.2%）
- **时间跨度**：2023-07-26 → 2025-12-19（877 天）
  - 2025-10/11/12 占比最高（近三个月约 64%+）
- **版本信息**：105 个版本号；缺失版本 225 条
- **“有用”数（thumbsUpCount）异常值**：
  - 最大值：61,832
  - thumbs ≥ 100：416 条（可用于“代表性/影响力”加权分析）
- **评分与文本长度关系（平均字符数）**：
  - 5★：197.2；4★：212.9；3★：256.2；2★：289.8；1★：278.8
- **月度平均评分趋势**：
  - 2025-08 低点约 3.06；2025-11/12 回升到约 3.77（可作为产品版本/事件分析切入点）

> 结论：这份 Google Play 20k 数据已经满足“监督式情感分类”的基本条件（**评分=标签**，文本=特征），且字段完整、时间跨度够长，适合作为 Phase I 的主训练集。

### 2) Apple App Store — ChatGPT（样本集/对照集）

- **路径（样本输出）**：`results/apple_store_reviews_ChatGPT_20251210_213927.json` / `.csv`
- **来源方式**：`explore/test_apple_store.py` 直接调用 Apple RSS（`itunes.apple.com/.../rss/customerreviews/...`）
- **规模**：500 条（受 RSS 单区/分页上限影响）
- **字段**：`review_id/user_name/rating/title/review_text/timestamp/app_version`

> 结论：Apple RSS 的实现非常轻量，适合作为“跨平台对照集”，但规模上限较低，不适合单独作为大规模训练主数据。

### 3) `results/` 中的额外样本

- **Google Play 样本**：`results/google_play_reviews_ChatGPT_20251210_214037.json`（600 条，含 app 元信息 + reviews 列表）
- **其他 App 可行性样本**：Google Drive / Instagram（用于验证脚本泛化能力）
- **Trustpilot 样本**：`results/trustpilot_reviews_test.json`（40 条）

---

## 结论更新：数据源策略（Recommendation, Phase I）

结合“可访问性 + 数据质量 + 规模 + 可维护性”，目前建议将 Phase I 主数据源调整为：

- **Primary（主数据源）**：Google Play（ChatGPT 20k，已就绪）
- **Secondary（对照/补充）**：Apple App Store（500，做跨平台一致性验证/域迁移）
- **Future Option（备选扩展）**：Trustpilot（对“品牌/公司评论”场景更合适；若要做“电商/服务口碑”可作为第二条业务线）

---

## 现状与缺口（下一步该做什么）

### 1) 统一数据 schema（建议）

当前不同来源字段命名略有差异（例如 `reviewId` vs `review_id`、`content` vs `review_text`）。建议在 `scripts/` 增加统一的清洗/映射输出（例如统一为：`source/platform/app_id/review_id/rating/text/title/timestamp/version/helpful_count`），并落盘到 `data/processed/`。

### 2) 建模基线（建议优先落地）

- **任务**：评分 → 情感标签（例如 1-2=negative，3=neutral，4-5=positive；或 1..5 多分类）
- **基线**：TF-IDF + 线性模型 / 轻量 Transformer（先做可解释 & 可复现）
- **评估**：按时间切分（train: 2023–2025-09；test: 2025-10–12）避免信息泄漏

### 3) 质量与噪声处理（建议）

- 处理极端“有用数”与短评（可选：按 `thumbsUpCount` 加权，或剔除过短文本）
- 语言检测（Apple 数据里已出现非英文；Google Play 数据可能多语混合）

---

## 历史记录：早期平台可行性评估（Web 平台）

以下内容为项目早期阶段对 Amazon/Trustpilot/Yelp/Reddit 的抓取可行性评估记录（仍有参考价值，尤其在需要扩展到“非应用商店评论”时）。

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
