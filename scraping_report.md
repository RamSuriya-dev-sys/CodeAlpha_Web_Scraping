# 1. Project Title
**CodeAlpha Web Scraping — Book Catalog Data Scraping, Cleaning & Validation Report**

**Internship:** CodeAlpha Data Analytics Internship (Optional Task 3)  
**Target Website:** https://books.toscrape.com/  
**Raw Dataset:** `data/raw/books_data.csv`  
**Cleaned Dataset:** `data/processed/cleaned_books_data.csv`

---

## 2. Introduction

Businesses, analysts, and e-commerce teams often rely on structured product catalog data—such as titles, prices, customer ratings, and stock availability—to benchmark competitors and understand pricing patterns. When no public API or downloadable CSV exists, **web scraping** provides an automated way to collect publicly visible HTML data into structured tabular datasets.

This report documents the end-to-end **Book Data Scraping and Processing** project built in Python. Using **Requests**, **BeautifulSoup4**, and **Pandas**, the pipeline scrapes all 50 catalog pages of [Books to Scrape](https://books.toscrape.com/), stores the raw output, cleans and standardizes every field, validates data quality with automated PASS/FAIL checks, and summarizes key catalog findings.

---

## 3. Problem Statement

Product listings on e-commerce websites are spread across dozens of paginated HTML pages, with prices formatted as currency strings (e.g., `£51.77`), ratings encoded inside CSS class names (e.g., `star-rating Three`), and relative product URLs that differ across page depths. Manually copying 1,000 product entries is slow and error-prone. An automated, fault-tolerant Python pipeline is needed to scrape every page, resolve links cleanly, convert fields into analysis-ready types, and validate dataset integrity.

---

## 4. Project Objectives

1. **Scrape responsibly** from `https://books.toscrape.com/` using a `requests.Session()`, polite `User-Agent`, request timeouts, and small inter-page delays.
2. **Handle pagination automatically** by following `li.next a` links across all catalog pages without hardcoding page counts.
3. **Extract five core fields** for every book: `title`, `price`, `rating`, `availability`, and `product_url`.
4. **Preserve raw data** in `data/raw/books_data.csv` and create a clean, validated dataset in `data/processed/cleaned_books_data.csv`.
5. **Run automated PASS/FAIL quality checks** covering schema, missing values, duplicates, numeric pricing, rating bounds, availability consistency, and valid URLs.
6. **Produce a transparent statistical summary** and beginner-friendly documentation suitable for GitHub submission.

---

## 5. Website Used

- **URL:** https://books.toscrape.com/
- **Page Title:** `All products | Books to Scrape - Sandbox`
- **Catalog Size:** `1,000` books across `50` paginated listing pages (`20` books per page)
- **Why Suitable:** It is an open educational sandbox specifically created for practicing web scraping—served as static HTML (`article.product_pod` cards), free of login walls, CAPTCHAs, or `robots.txt` restrictions (`robots.txt` returns `404`).

---

## 6. Technologies and Libraries

| Technology | Role in Project |
| :--- | :--- |
| **Python (`3.14.5`; compatible with `3.13+`)** | Core language and virtual environment (`.venv`) |
| **Requests (`2.34.2`)** | HTTP requests, session reuse, timeouts, and status error checking |
| **BeautifulSoup4 (`4.15.0`)** | HTML parsing (`html.parser`) and CSS selector extraction |
| **Pandas (`2.3.3`)** | DataFrame structuring, cleaning, deduplication, validation, and CSV export |

---

## 7. Project Structure

```text
CodeAlpha_Product_Data_Scraper/
├── data/
│   ├── raw/
│   │   └── books_data.csv              # Raw scraped dataset (1,000 x 5)
│   └── processed/
│       └── cleaned_books_data.csv      # Cleaned & validated dataset (1,000 x 5)
├── reports/
│   └── scraping_report.md              # This final technical report
├── src/
│   ├── scraper.py                      # Automated multi-page scraper
│   └── data_validation.py              # Cleaning, validation & summary pipeline
├── .gitignore
├── README.md
└── requirements.txt
```

---

## 8. Web Scraping Methodology

Implemented in `src/scraper.py`:
- **Session & Polite Headers:** Opens a single `requests.Session()` with a clear `User-Agent` (`CodeAlpha-BookScraper/1.0 (Educational Python Learning Project)`).
- **Encoding-Safe Parsing:** Parses `response.content` (raw UTF-8 bytes) with `BeautifulSoup(..., "html.parser")` rather than `response.text`, preventing `£` from misdecoding as `Â£`.
- **Pagination Following:** Starts at `https://books.toscrape.com/` and follows the actual `li.next a` link using `urllib.parse.urljoin(current_url, href)` until no `next` button remains (`50` pages total). A `visited_urls` set prevents infinite loops.
- **Rate Limiting & Error Handling:** Applies a `15s` timeout per request, raises HTTP errors immediately via `response.raise_for_status()`, wraps requests in `try/except requests.exceptions.RequestException`, and pauses `0.25s` between page fetches.

---

## 9. Data Extraction Process

For each `article.product_pod` card on every listing page, `parse_books_from_page()` extracts:
1. **`title`:** Read from `h3 a["title"]` (falling back to link text), preserving complete untruncated book titles.
2. **`price`:** Extracted from `p.price_color` (e.g., `£51.77`).
3. **`rating`:** Extracted from the second CSS class on `p.star-rating` (e.g., `Three`) and mapped via `RATING_MAP` (`One=1` through `Five=5`).
4. **`availability`:** Extracted from `p.instock.availability` with surrounding whitespace stripped (`In stock`).
5. **`product_url`:** Resolved from `h3 a["href"]` using `urljoin(page_url, relative_url)` so both Page 1 (`catalogue/...`) and Pages 2–50 (`...`) resolve into valid absolute `https://books.toscrape.com/catalogue/...` URLs.

---

## 10. Data Cleaning and Preprocessing

Implemented in `src/data_validation.py` without modifying `data/raw/books_data.csv`:
- **Column Normalization:** Maps known header aliases to canonical names (`title`, `price`, `rating`, `availability`, `product_url`).
- **Whitespace Cleanup:** Normalizes extra spaces across text fields.
- **Price Cleaning:** Strips currency symbols (`£`, `$`, `€`), commas, and spaces, converts to `float64`, and treats non-positive prices as invalid (`NA`).
- **Rating Cleaning:** Safely handles both textual ratings (`One`–`Five`, case-insensitive) and numeric ratings (`1`–`5`), converting unexpected values to `NA` rather than guessing.
- **Availability Standardization:** Standardizes `"in stock"` → `"In Stock"` (and `"out of stock"` → `"Out of Stock"` when present) while preserving meaningful stock status.
- **URL Validation:** Verifies every `product_url` uses `http` or `https` with a valid network host without altering valid URLs.
- **Missing & Duplicate Handling:** Drops rows only if essential fields (`title`, `price`, `product_url`) are missing (`0` rows dropped), and deduplicates by unique `product_url` (`0` rows removed).

---

## 11. Data Validation

`validate_data()` reloads the persisted `data/processed/cleaned_books_data.csv` file from disk and runs eight automated checks:

| Validation Check | Result | Verified Detail |
| :--- | :---: | :--- |
| Output CSV exists | **PASS** | `data/processed/cleaned_books_data.csv` present |
| Required columns exist | **PASS** | `['title', 'price', 'rating', 'availability', 'product_url']` |
| Zero missing values | **PASS** | Total missing = `0` |
| Zero duplicate product URLs | **PASS** | Duplicate URLs = `0` |
| Price is numeric and positive | **PASS** | `dtype=float64`, min=`10.00`, max=`59.99` |
| Rating values between 1 and 5 | **PASS** | Unique ratings: `[1, 2, 3, 4, 5]` |
| Availability values consistent | **PASS** | Unique values: `['In Stock']` |
| Product URLs valid (HTTP/HTTPS) | **PASS** | Valid URLs: `1000/1000` |

---

## 12. Statistical Summary

Calculated directly from `data/processed/cleaned_books_data.csv`:

| Metric | Observed Value |
| :--- | :--- |
| Total Books Scraped (Raw) | `1,000` |
| Total Books After Cleaning | `1,000` |
| Missing Values (Before / After) | `0` / `0` |
| Duplicate Records Removed (by `product_url`) | `0` |
| Average Book Price | `£35.07` (std dev: `£14.45`) |
| Minimum Book Price | `£10.00` |
| Maximum Book Price | `£59.99` |
| Median Book Price | `£35.98` (Q1: `£22.11`, Q3: `£47.46`) |
| Availability Distribution | `In Stock`: `1,000` (`100.0%`) |

**Rating Distribution & Average Price by Star Rating:**

| Star Rating | Book Count | Share (%) | Mean Price | Median Price |
| :---: | :---: | :---: | :---: | :---: |
| `1 Star` | `226` | `22.6%` | `£34.56` | `£34.77` |
| `2 Stars` | `196` | `19.6%` | `£34.81` | `£36.22` |
| `3 Stars` | `203` | `20.3%` | `£34.69` | `£33.78` |
| `4 Stars` | `179` | `17.9%` | `£36.09` | `£37.80` |
| `5 Stars` | `196` | `19.6%` | `£35.37` | `£36.90` |

---

## 13. Key Findings

1. **Complete Catalog Coverage:** Following pagination cleanly across all 50 pages collected all **1,000 books** listed on the homepage (`0` missing pages or broken links).
2. **Balanced Price Distribution:** Book prices span **£10.00 to £59.99** with a mean (**£35.07**) very close to the median (**£35.98**), indicating an almost symmetric price spread across the catalog.
3. **Price Extremes:** The lowest-priced title is *"An Abundance of Katherines"* (**£10.00**, 5 stars), while the highest-priced title is *"The Perfect Play (Play by Play #1)"* (**£59.99**, 3 stars).
4. **Evenly Spread Star Ratings:** Ratings are distributed fairly evenly across 1–5 stars (between `17.9%` and `22.6%` per tier), and average prices are nearly identical across rating tiers (`£34.56` to `£36.09`)—showing higher-rated books are not priced higher in this catalog.
5. **Same Title, Different Listings:** `"The Star-Touched Queen"` appears twice on the website with two unique product URLs and prices (`£46.02` at `_764/index.html` and `£32.30` at `_642/index.html`), proving why deduplicating by **`product_url`** rather than `title` alone prevents losing legitimate catalog entries.

---

## 14. Challenges and Solutions

- **Relative URL Differences Across Pages:** On Page 1, book links begin with `catalogue/...`, whereas on Pages 2–50 they are relative to `/catalogue/`. Using `urllib.parse.urljoin(current_url, href)` resolved all 1,000 product URLs and all 49 `next` pagination links accurately.
- **Currency Symbol Encoding (`£`):** Relying on `response.text` can misinterpret UTF-8 pound signs as `Â£`. Passing raw `response.content` bytes directly to BeautifulSoup and exporting CSVs with `encoding="utf-8"` preserved `£` cleanly.
- **Duplicate Title Edge Case:** Detecting `1` repeated title with `0` repeated URLs highlighted the importance of using `product_url` as the unique listing key during deduplication.

---

## 15. Limitations

- **Sandbox Demo Data:** `books.toscrape.com` is a synthetic training store, so prices, ratings, and `100%` in-stock availability do not reflect real-world retail market behavior.
- **Listing-Page Scope:** Scraping only catalog listing pages captures 5 core fields (`title`, `price`, `rating`, `availability`, `product_url`); additional attributes such as book category, UPC, tax, and exact stock counts live on individual product detail pages and were intentionally not fetched to avoid 1,000 extra requests.
- **Point-in-Time Snapshot:** Scraped outputs represent a single snapshot and do not track historical price changes.

---

## 16. Conclusion

This project successfully delivers a clean, modular, and ethical Python web scraping workflow—extracting **1,000 book records** from all 50 catalog pages of `books.toscrape.com`, cleaning and converting prices and ratings into reliable numerical formats, confirming all **8/8 PASS** validation checks on `data/processed/cleaned_books_data.csv`, and documenting every step clearly for reproducible execution and GitHub review.
