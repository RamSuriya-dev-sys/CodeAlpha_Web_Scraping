CodeAlpha Web Scraping

A Python-based web scraping project developed as part of the **CodeAlpha Data Analytics Internship**. This project collects book information from the Books to Scrape practice website, processes the extracted data and saves it in structured CSV files.

 Project Overview

The project demonstrates how Python can be used to collect publicly available website data, clean it and prepare it for further analysis.

 Objectives

- Extract book information from a public website.
- Understand HTML parsing and pagination.
- Collect structured information using BeautifulSoup.
- Clean and validate scraped data using Pandas.
- Generate reusable CSV datasets.

 Website

[Books to Scrape](https://books.toscrape.com/)

Technologies Used

- Python
- Requests
- BeautifulSoup4
- Pandas

 Features

- Automated book data extraction.
- Pagination handling.
- Book title, price, rating and availability extraction.
- Product URL collection.
- Duplicate detection and removal.
- Price and rating conversion.
- Missing-value checks.
- Data validation.
- CSV dataset generation.

 Project Structure

```text
CodeAlpha_Web_Scraping/
├── data/
│   ├── raw/
│   │   └── books_data.csv
│   └── processed/
│       └── cleaned_books_data.csv
├── src/
│   ├── scraper.py
│   └── data_validation.py
├── reports/
│   └── scraping_report.md
├── requirements.txt
├── README.md
└── .gitignore
```



 Dataset Description

| Column | Description |
|---|---|
| title | Book title |
| price | Book price |
| rating | Numerical star rating (1–5) |
| availability | Book availability status |
| product_url | Product webpage URL |

 Dataset Files

- Raw dataset: `data/raw/books_data.csv`
- Cleaned dataset: `data/processed/cleaned_books_data.csv`

 Installation

Clone the repository:

```bash
git clone https://github.com/RamSuriya-dev-sys/CodeAlpha_Web_Scraping.git
cd CodeAlpha_Web_Scraping
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

 How to Run

Run the scraper:

```bash
python src/scraper.py
```

Run data cleaning and validation:

```bash
python src/data_validation.py
```

Results and Analysis

The project generates raw and cleaned CSV datasets and performs statistical summaries and data validation.

For exact scraping statistics, rating distributions, price analysis and validation results, refer to:

`reports/scraping_report.md`

 Learning Outcomes

Through this project, I learned:

- How web scraping works.
- How to send HTTP requests.
- How to parse HTML using BeautifulSoup.
- How to handle website pagination.
- How to clean data using Pandas.
- How to validate and export datasets.
- How to organize a Python project for GitHub.

 Conclusion

This project provided practical experience in web scraping, data extraction, data preprocessing and validation using Python.

Developed as part of the **CodeAlpha Data Analytics Internship**.

**GitHub:** [RamSuriya-dev-sys](https://github.com/RamSuriya-dev-sys)
