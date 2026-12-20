# CodeAlpha Web Scraping

### Project Overview
This project is a beginner-friendly, production-structured **Python Web Scraping and Data Processing** pipeline that collects product catalog data from a live bookstore sandbox, cleans and standardizes the extracted records, validates data quality with automated checks, and exports an analysis-ready CSV dataset.

---

### Internship Information
- **Internship:** CodeAlpha Data Analytics Internship
- **Task:** Web Scraping (Optional Task 3)
- **Project:** Book Data Scraping and Processing

---

### Objectives
- Practice ethical, reliable web scraping on a public HTML sandbox website.
- Scrape all paginated book catalog pages automatically without hardcoding page numbers.
- Extract book titles, prices, star ratings, stock availability, and absolute product URLs.
- Clean currency symbols, standardize text fields, and validate the processed dataset with PASS/FAIL checks.
- Generate an accurate statistical summary and a complete technical report.

---

### Website
https://books.toscrape.com/

---

### Technologies Used
- **Python** (tested on `3.14.5`; compatible with `3.13+`)
- **Requests** (`>=2.31.0,<3.0.0`)
- **BeautifulSoup4** (`>=4.12.0,<5.0.0`)
- **Pandas** (`>=2.2.0,<3.0.0`)

---

### Features
- Automated website scraping using a persistent `requests.Session()` with polite headers and timeouts.
- Automatic pagination handling by following `li.next a` links across all 50 catalog pages.
- Book information extraction (`title`, `price`, `rating`, `availability`, `product_url`).
- Data cleaning (whitespace normalization, invalid-row filtering, safe encoding handling).
- Duplicate removal using unique `product_url` identifiers.
- Price conversion (stripping `£` and converting to numeric `float64`).
- Star rating conversion (mapping textual/numeric ratings into `1–5` integers).
- Automated 8-point data validation with clear `PASS`/`FAIL` output.
- Raw and cleaned CSV dataset generation plus statistical summary reporting.

---

### Project Structure

```text
CodeAlpha_Product_Data_Scraper/
│
├── data/
│   ├── raw/
│   │   └── books_data.csv              # Raw scraped dataset (1,000 rows x 5 columns)
│   └── processed/
│       └── cleaned_books_data.csv      # Cleaned & validated dataset (1,000 rows x 5 columns)
│
├── reports/
│   └── scraping_report.md              # Full 16-section technical report
│
├── src/
│   ├── scraper.py                      # Multi-page web scraper
│   └── data_validation.py              # Cleaning, validation, and statistical summary script
│
├── .gitignore
├── README.md
└── requirements.txt
```

---

### Installation Instructions

Run these Windows PowerShell commands from your workspace directory:

1. **Clone the repository** (and move into the project folder):
   ```powershell
   git clone https://github.com/<your-username>/CodeAlpha_Product_Data_Scraper.git
   cd CodeAlpha_Product_Data_Scraper
   ```
2. **Create a virtual environment:**
   ```powershell
   python -m venv .venv
   ```
   *(If bare `python` is not on your PATH on Windows, use the full path to your installed `python.exe`.)*
   Activate it in PowerShell:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
3. **Install requirements:**
   ```powershell
   pip install -r requirements.txt
   ```
4. **Run the scraper:**
   ```powershell
   python src/scraper.py
   ```
5. **Run the data validation and cleaning script:**
   ```powershell
   python src/data_validation.py
   ```

---

### Dataset Description

- **Raw CSV:** [data/raw/books_data.csv](data/raw/books_data.csv) (`1,000` rows × `5` columns)
- **Cleaned CSV:** [data/processed/cleaned_books_data.csv](data/processed/cleaned_books_data.csv) (`1,000` rows × `5` columns)

| Column | Type (Cleaned) | Description |
| :--- | :--- | :--- |
| `title` | `object` | Full book title extracted from the catalog card |
| `price` | `float64` | Book price in GBP (`£` symbol removed in cleaned CSV) |
| `rating` | `int64` | Star rating on a `1` to `5` integer scale |
| `availability` | `object` | Standardized stock availability status (`In Stock`) |
| `product_url` | `object` | Valid absolute `https://` URL to the book's detail page |

---

### Results and Key Findings
- **Total Books Scraped & Retained:** **1,000 books** across all **50 catalog pages** (`0` missing values, `0` duplicate URLs removed).
- **Price Summary:** Average price **£35.07** (median **£35.98**, range **£10.00 – £59.99**, std dev **£14.45**).
- **Rating Distribution:** `1 Star`: **226** (`22.6%`), `2 Stars`: **196** (`19.6%`), `3 Stars`: **203** (`20.3%`), `4 Stars`: **179** (`17.9%`), `5 Stars`: **196** (`19.6%`).
- **Availability:** **1,000 / 1,000 (`100.0%`)** listed as `In Stock`.
- **Catalog Observation:** `"The Star-Touched Queen"` appears twice with distinct product URLs and prices (`£46.02` and `£32.30`), demonstrating why deduplication by `product_url` preserves valid listings.
- **Full Report:** See [reports/scraping_report.md](reports/scraping_report.md) for full methodology, validation tables, and findings.

---

### How to Run

From the project root (`CodeAlpha_Product_Data_Scraper`) with `.venv` activated:

```powershell
# Step 1: Scrape all 50 pages and save data/raw/books_data.csv
python src/scraper.py

# Step 2: Clean, validate (PASS/FAIL checks), summarize, and save data/processed/cleaned_books_data.csv
python src/data_validation.py
```

---

### Conclusion
This project demonstrates a complete, reproducible Python web scraping workflow from live HTML extraction to validated, analysis-ready CSV data. All 1,000 catalog books were collected responsibly, converted into clean numeric and standardized fields, verified across 8 automated PASS/FAIL checks, and documented for GitHub review.
