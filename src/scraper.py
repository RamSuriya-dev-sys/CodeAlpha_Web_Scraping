"""
Web scraper for collecting book catalog data from https://books.toscrape.com/.

This beginner-friendly script fetches all catalog pages by following the site's
pagination links, extracts book details with BeautifulSoup4, validates the
collected records, and saves the raw dataset to `data/raw/books_data.csv`.
"""

from pathlib import Path
import time
from urllib.parse import urljoin

from bs4 import BeautifulSoup
import pandas as pd
import requests


# Base configuration
BASE_URL = "https://books.toscrape.com/"
REQUEST_TIMEOUT = 15
REQUEST_DELAY_SECONDS = 0.25
HEADERS = {
    "User-Agent": "CodeAlpha-BookScraper/1.0 (Educational Python Learning Project)"
}

# Mapping from the CSS rating word on the page to a numeric 1-5 scale
RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}

# Resolve project paths relative to this script
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_OUTPUT_PATH = PROJECT_ROOT / "data" / "raw" / "books_data.csv"


def fetch_page(session: requests.Session, url: str) -> BeautifulSoup:
    """
    Download a single web page and parse its HTML content with BeautifulSoup.

    Parameters
    ----------
    session : requests.Session
        Reusable HTTP session with headers.
    url : str
        Full URL of the page to fetch.

    Returns
    -------
    BeautifulSoup
        Parsed HTML tree of the page.
    """
    response = session.get(url, timeout=REQUEST_TIMEOUT)
    # Raise an exception immediately for 4xx/5xx HTTP errors
    response.raise_for_status()
    # Parse raw bytes so UTF-8 symbols like '£' decode cleanly
    return BeautifulSoup(response.content, "html.parser")


def extract_star_rating(book_card: BeautifulSoup) -> int | None:
    """
    Extract the 1-5 star rating from a book card's CSS class list.

    Example HTML: <p class="star-rating Three">
    """
    rating_tag = book_card.select_one("p.star-rating")
    if rating_tag is None:
        return None

    for css_class in rating_tag.get("class", []):
        if css_class in RATING_MAP:
            return RATING_MAP[css_class]
    return None


def parse_books_from_page(soup: BeautifulSoup, page_url: str) -> list[dict]:
    """
    Extract book records from all book cards on a single catalog page.

    Parameters
    ----------
    soup : BeautifulSoup
        Parsed HTML of the listing page.
    page_url : str
        URL of the current listing page (used to build full product URLs).

    Returns
    -------
    list of dict
        Extracted book records with title, price, rating, availability, and URL.
    """
    books = []
    book_cards = soup.select("article.product_pod")

    for card in book_cards:
        # 1. Book title and relative product link
        title_link = card.select_one("h3 a")
        title = (
            title_link.get("title", "").strip()
            or title_link.get_text(strip=True)
            if title_link
            else None
        )
        relative_url = title_link.get("href", "").strip() if title_link else ""
        product_url = urljoin(page_url, relative_url) if relative_url else None

        # 2. Price text (e.g., "£51.77")
        price_tag = card.select_one("p.price_color")
        price = price_tag.get_text(strip=True) if price_tag else None

        # 3. Star rating (1 to 5)
        rating = extract_star_rating(card)

        # 4. Availability text (e.g., "In stock")
        avail_tag = card.select_one("p.instock.availability")
        availability = avail_tag.get_text(strip=True) if avail_tag else None

        books.append(
            {
                "title": title,
                "price": price,
                "rating": rating,
                "availability": availability,
                "product_url": product_url,
            }
        )

    return books


def get_next_page_url(soup: BeautifulSoup, current_url: str) -> str | None:
    """
    Find the 'next' pagination link on the current page and return its full URL.
    Returns None when the last page is reached.
    """
    next_link = soup.select_one("li.next a")
    if next_link is None:
        return None

    href = next_link.get("href", "").strip()
    return urljoin(current_url, href) if href else None


def scrape_all_books(start_url: str = BASE_URL) -> pd.DataFrame:
    """
    Scrape all available book pages starting from `start_url` by following
    the site's pagination links sequentially.

    Returns
    -------
    pd.DataFrame
        DataFrame containing all scraped book records.
    """
    all_records: list[dict] = []
    visited_urls: set[str] = set()
    current_url: str | None = start_url
    page_number = 0

    with requests.Session() as session:
        session.headers.update(HEADERS)

        while current_url and current_url not in visited_urls:
            visited_urls.add(current_url)
            page_number += 1

            try:
                soup = fetch_page(session, current_url)
            except requests.exceptions.RequestException as exc:
                print(f"Error fetching page {page_number} ({current_url}): {exc}")
                break

            page_books = parse_books_from_page(soup, current_url)
            if not page_books:
                print(f"Warning: No book cards found on page {page_number} ({current_url}).")

            all_records.extend(page_books)
            print(
                f"Page {page_number:2d}: scraped {len(page_books)} books "
                f"(Total so far: {len(all_records)})"
            )

            next_url = get_next_page_url(soup, current_url)
            if next_url:
                # Polite delay before requesting the next page
                time.sleep(REQUEST_DELAY_SECONDS)
            current_url = next_url

    return pd.DataFrame(all_records)


def save_scraped_data(df: pd.DataFrame, output_path: Path = RAW_OUTPUT_PATH) -> Path:
    """Save the scraped DataFrame to CSV using Pandas."""
    if df.empty:
        raise ValueError("Cannot save an empty DataFrame.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False, encoding="utf-8")
    return output_path


def validate_scraped_data(df: pd.DataFrame) -> None:
    """
    Print validation checks for total count, shape, missing values,
    duplicate titles/URLs, sample rows, and price/rating format checks.
    """
    print("\n" + "=" * 60)
    print("SCRAPED DATASET VALIDATION SUMMARY")
    print("=" * 60)
    print(f"Total books collected: {len(df)}")
    print(f"Dataset shape: {df.shape[0]} rows x {df.shape[1]} columns")

    print("\nMissing values per column:")
    print(df.isnull().sum().to_string())

    dup_titles = int(df["title"].duplicated().sum()) if "title" in df.columns else 0
    dup_urls = int(df["product_url"].duplicated().sum()) if "product_url" in df.columns else 0
    print(f"\nDuplicate book titles: {dup_titles}")
    print(f"Duplicate product URLs: {dup_urls}")

    # Confirm prices parse cleanly as positive numbers
    numeric_prices = pd.to_numeric(
        df["price"].astype(str).str.replace("£", "", regex=False).str.strip(),
        errors="coerce",
    )
    invalid_prices = int(numeric_prices.isnull().sum())
    print(
        f"\nPrice validation -> Invalid: {invalid_prices}, "
        f"Min: £{numeric_prices.min():.2f}, Max: £{numeric_prices.max():.2f}"
    )

    # Confirm ratings fall cleanly in 1..5
    valid_ratings = df["rating"].isin([1, 2, 3, 4, 5]).all()
    print(f"Rating validation -> All values in 1..5: {valid_ratings}")
    print("Rating value counts:")
    print(df["rating"].value_counts().sort_index().to_string())

    print("\nFirst 10 scraped records:")
    print(df.head(10).to_string())
    print("=" * 60)


def main() -> None:
    """Run the complete scraping, saving, and validation workflow."""
    print(f"Starting scraper on: {BASE_URL}")
    df = scrape_all_books(BASE_URL)

    if df.empty:
        raise RuntimeError("No records were scraped. Check network connectivity or HTML selectors.")

    saved_path = save_scraped_data(df, RAW_OUTPUT_PATH)
    print(f"\nSaved scraped dataset to: {saved_path}")
    validate_scraped_data(df)


if __name__ == "__main__":
    main()
