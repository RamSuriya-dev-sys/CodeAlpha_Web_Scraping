"""
Data cleaning, processing, and validation script for the Book Data Scraper project.

This script inspects `data/raw/books_data.csv` without modifying it, cleans
prices, ratings, availability, missing values, duplicates, and URLs, exports
the processed dataset to `data/processed/cleaned_books_data.csv`, runs PASS/FAIL
validation checks, and prints a statistical summary.
"""

from pathlib import Path
from urllib.parse import urlparse
import pandas as pd


# Resolve project paths relative to this script's location
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "books_data.csv"
CLEANED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "cleaned_books_data.csv"

EXPECTED_COLUMNS = ["title", "price", "rating", "availability", "product_url"]

# Optional column alias mapping if an external CSV uses slightly different headers
COLUMN_ALIASES = {
    "book_title": "title",
    "Book title": "title",
    "Price": "price",
    "star_rating": "rating",
    "Star rating": "rating",
    "Availability": "availability",
    "url": "product_url",
    "Product URL": "product_url",
}

TEXT_RATING_MAP = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
}


def is_valid_http_url(value: object) -> bool:
    """Return True if `value` is a valid absolute HTTP or HTTPS URL."""
    if not isinstance(value, str) or not value.strip():
        return False
    parsed = urlparse(value.strip())
    return parsed.scheme.lower() in {"http", "https"} and bool(parsed.netloc)


def load_data(file_path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """
    Load the raw scraped CSV dataset and standardize expected column names.

    Parameters
    ----------
    file_path : Path
        Path to `data/raw/books_data.csv`.

    Returns
    -------
    pd.DataFrame
        Loaded DataFrame.
    """
    if not file_path.exists():
        raise FileNotFoundError(
            f"Raw dataset not found at: {file_path}\n"
            "Run 'python src/scraper.py' first to generate the raw dataset."
        )

    try:
        df = pd.read_csv(file_path, encoding="utf-8")
    except pd.errors.EmptyDataError as exc:
        raise ValueError(f"The CSV file at {file_path} is empty.") from exc
    except pd.errors.ParserError as exc:
        raise ValueError(f"Could not parse CSV file at {file_path}: {exc}") from exc

    if df.empty:
        raise ValueError(f"The dataset at {file_path} contains 0 rows.")

    # Map known alternative column names cleanly without modifying the raw file
    rename_map = {col: COLUMN_ALIASES[col] for col in df.columns if col in COLUMN_ALIASES}
    if rename_map:
        df = df.rename(columns=rename_map)

    return df


def inspect_data(df: pd.DataFrame) -> dict:
    """
    Inspect the raw DataFrame: sample rows, shape, columns, types,
    missing values, duplicates, and potential formatting inconsistencies.
    """
    print("=" * 65)
    print("RAW DATASET INSPECTION")
    print("=" * 65)
    print(f"Dataset Shape: {df.shape[0]} rows x {df.shape[1]} columns")

    missing_cols = [col for col in EXPECTED_COLUMNS if col not in df.columns]
    print(f"All Expected Columns Present: {len(missing_cols) == 0}")
    if missing_cols:
        print(f"Missing Expected Columns: {missing_cols}")

    print("\nColumn Names & Data Types:")
    print(df.dtypes.to_string())

    missing_series = df.isnull().sum()
    total_missing = int(missing_series.sum())
    print(f"\nMissing Values Per Column (Total = {total_missing}):")
    print(missing_series.to_string())

    exact_dups = int(df.duplicated().sum())
    url_dups = int(df["product_url"].duplicated().sum()) if "product_url" in df.columns else 0
    title_dups = int(df["title"].duplicated().sum()) if "title" in df.columns else 0
    print(f"\nExact Duplicate Rows: {exact_dups}")
    print(f"Duplicate Product URLs: {url_dups}")
    print(f"Duplicate Book Titles: {title_dups}")

    # Check inconsistent formatting in raw values
    if "availability" in df.columns:
        print(f"Unique Raw Availability Values: {df['availability'].dropna().unique().tolist()}")
    if "rating" in df.columns:
        print(f"Unique Raw Rating Values: {df['rating'].dropna().unique().tolist()}")
    if "product_url" in df.columns:
        invalid_urls = int((~df["product_url"].apply(is_valid_http_url)).sum())
        print(f"Invalid Raw Product URLs: {invalid_urls}")

    print("\nFirst 10 Records (Raw):")
    print(df.head(10).to_string())
    print("=" * 65)

    return {
        "raw_shape": df.shape,
        "missing_before": missing_series.to_dict(),
        "total_missing_before": total_missing,
        "url_dups_before": url_dups,
        "missing_expected_columns": missing_cols,
    }


def _clean_rating_value(value: object) -> float | int | None:
    """Convert textual ('One'..'Five') or numeric ratings into an integer 1..5."""
    if pd.isna(value):
        return None

    # Handle numeric values directly
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if float(value).is_integer() and 1 <= int(value) <= 5:
            return int(value)
        return None

    text = str(value).strip().lower()
    if text in TEXT_RATING_MAP:
        return TEXT_RATING_MAP[text]

    # Handle numeric strings like "3" or "3.0"
    try:
        numeric_val = float(text)
        if numeric_val.is_integer() and 1 <= int(numeric_val) <= 5:
            return int(numeric_val)
    except ValueError:
        pass

    return None


def _clean_availability_value(value: object) -> str | None:
    """Standardize availability text while preserving meaningful stock status."""
    if pd.isna(value):
        return None

    text = " ".join(str(value).strip().split())
    if not text:
        return None

    lowered = text.lower()
    if lowered == "in stock":
        return "In Stock"
    if lowered == "out of stock":
        return "Out of Stock"
    if lowered.startswith("in stock"):
        # Preserve extra detail such as "(22 available)" with standardized prefix
        return "In Stock" + text[len("in stock") :]
    return text


def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Clean and standardize the raw scraped dataset without inventing values.

    Returns
    -------
    tuple of (pd.DataFrame, dict)
        Cleaned DataFrame and a dictionary of cleaning metrics.
    """
    missing_expected = [col for col in EXPECTED_COLUMNS if col not in df.columns]
    if missing_expected:
        raise ValueError(f"Cannot clean dataset; missing required columns: {missing_expected}")

    cleaned = df.copy()

    # 1. Clean text columns (strip extra spaces; convert empty strings to NA)
    for col in ["title", "availability", "product_url"]:
        cleaned[col] = cleaned[col].where(cleaned[col].notna(), None)
        cleaned[col] = cleaned[col].apply(
            lambda v: " ".join(str(v).split()) if v is not None and str(v).strip() else None
        )

    # 2. Clean price: remove currency symbols (£, $, €) and commas, then convert to float
    cleaned["price"] = (
        cleaned["price"]
        .astype(str)
        .str.replace(r"[£$€,\s]", "", regex=True)
    )
    cleaned["price"] = pd.to_numeric(cleaned["price"], errors="coerce")
    # Negative or zero prices are invalid for retail catalog books
    cleaned.loc[cleaned["price"] <= 0, "price"] = pd.NA

    # 3. Clean rating: convert text ('One'..'Five') or numeric ratings safely to 1..5
    cleaned["rating"] = cleaned["rating"].apply(_clean_rating_value)
    cleaned["rating"] = pd.to_numeric(cleaned["rating"], errors="coerce").astype("Int64")

    # 4. Clean availability: standardize wording cleanly
    cleaned["availability"] = cleaned["availability"].apply(_clean_availability_value)

    # 5. Validate product_url without altering valid absolute HTTP/HTTPS URLs
    invalid_url_mask = ~cleaned["product_url"].apply(is_valid_http_url)
    invalid_urls_count = int(invalid_url_mask.sum())
    if invalid_urls_count > 0:
        cleaned.loc[invalid_url_mask, "product_url"] = None

    # 6. Remove rows only if essential identifying/analytical fields are missing
    rows_before_missing_drop = len(cleaned)
    cleaned = cleaned.dropna(subset=["title", "price", "product_url"]).copy()
    rows_dropped_missing = rows_before_missing_drop - len(cleaned)

    # 7. Remove duplicate records based on unique product_url
    rows_before_dedup = len(cleaned)
    cleaned = cleaned.drop_duplicates(subset=["product_url"], keep="first").copy()
    duplicates_removed = rows_before_dedup - len(cleaned)

    # Keep columns in canonical order and reset index
    cleaned = cleaned[EXPECTED_COLUMNS].reset_index(drop=True)

    # Convert rating to standard int64 if no nulls remain
    if cleaned["rating"].isnull().sum() == 0:
        cleaned["rating"] = cleaned["rating"].astype("int64")

    cleaning_info = {
        "rows_dropped_missing": rows_dropped_missing,
        "duplicates_removed": duplicates_removed,
        "invalid_urls_nulled": invalid_urls_count,
        "cleaned_shape": cleaned.shape,
        "missing_after": cleaned.isnull().sum().to_dict(),
        "total_missing_after": int(cleaned.isnull().sum().sum()),
    }
    return cleaned, cleaning_info


def save_cleaned_data(df: pd.DataFrame, output_path: Path = CLEANED_DATA_PATH) -> Path:
    """Save the cleaned DataFrame to `data/processed/cleaned_books_data.csv`."""
    if df.empty:
        raise ValueError("Cannot save an empty cleaned DataFrame.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False, encoding="utf-8")
    return output_path


def validate_data(output_path: Path = CLEANED_DATA_PATH) -> list[dict]:
    """
    Run automated PASS/FAIL validation checks against the saved cleaned CSV.

    Returns
    -------
    list of dict
        Check results containing check name, status ('PASS'/'FAIL'), and detail.
    """
    results: list[dict] = []

    def record(name: str, passed: bool, detail: str) -> None:
        results.append(
            {"Check": name, "Status": "PASS" if passed else "FAIL", "Detail": detail}
        )

    # Check 1: Output CSV exists
    file_exists = output_path.exists()
    record("Output CSV exists", file_exists, str(output_path))

    if not file_exists:
        return results

    df = pd.read_csv(output_path, encoding="utf-8")

    # Check 2: Required columns exist
    has_required_cols = all(col in df.columns for col in EXPECTED_COLUMNS)
    record(
        "Required columns exist",
        has_required_cols,
        f"Columns: {df.columns.tolist()}",
    )

    # Check 3: Zero missing values
    total_missing = int(df.isnull().sum().sum())
    record("Zero missing values", total_missing == 0, f"Total missing: {total_missing}")

    # Check 4: Zero duplicate product URLs
    dup_urls = int(df["product_url"].duplicated().sum()) if "product_url" in df.columns else -1
    record("Zero duplicate product URLs", dup_urls == 0, f"Duplicate URLs: {dup_urls}")

    # Check 5: Price is numeric and positive
    price_numeric = pd.api.types.is_numeric_dtype(df["price"]) and bool((df["price"] > 0).all())
    record(
        "Price is numeric and positive",
        price_numeric,
        f"dtype={df['price'].dtype}, min={df['price'].min():.2f}, max={df['price'].max():.2f}",
    )

    # Check 6: Rating values are between 1 and 5
    ratings_valid = pd.api.types.is_numeric_dtype(df["rating"]) and bool(
        df["rating"].between(1, 5).all()
    )
    record(
        "Rating values between 1 and 5",
        ratings_valid,
        f"Unique ratings: {sorted(df['rating'].unique().tolist())}",
    )

    # Check 7: Availability values are consistent
    avail_values = sorted(df["availability"].dropna().unique().tolist())
    avail_consistent = len(avail_values) >= 1 and all(
        v.startswith(("In Stock", "Out of Stock")) for v in avail_values
    )
    record(
        "Availability values consistent",
        avail_consistent,
        f"Unique values: {avail_values}",
    )

    # Check 8: Product URLs are valid HTTP/HTTPS URLs
    urls_valid = bool(df["product_url"].apply(is_valid_http_url).all())
    record(
        "Product URLs valid (HTTP/HTTPS)",
        urls_valid,
        f"Valid URLs: {int(df['product_url'].apply(is_valid_http_url).sum())}/{len(df)}",
    )

    print("\n" + "=" * 65)
    print("CLEANED DATASET VALIDATION RESULTS")
    print("=" * 65)
    for item in results:
        print(f"[{item['Status']}] {item['Check']}: {item['Detail']}")
    print("=" * 65)

    return results


def generate_summary(df: pd.DataFrame, duplicates_removed: int = 0) -> dict:
    """
    Calculate and print a statistical summary directly from the cleaned DataFrame.
    """
    total_books = int(len(df))
    avg_price = float(df["price"].mean())
    min_price = float(df["price"].min())
    max_price = float(df["price"].max())
    median_price = float(df["price"].median())
    rating_dist = df["rating"].value_counts().sort_index().to_dict()
    avail_dist = df["availability"].value_counts().to_dict()
    total_missing = int(df.isnull().sum().sum())

    print("\n" + "=" * 65)
    print("CLEANED DATASET STATISTICAL SUMMARY")
    print("=" * 65)
    print(f"Total number of books:       {total_books}")
    print(f"Average book price:          £{avg_price:.2f}")
    print(f"Minimum book price:          £{min_price:.2f}")
    print(f"Maximum book price:          £{max_price:.2f}")
    print(f"Median book price:           £{median_price:.2f}")
    print(f"Total missing values:        {total_missing}")
    print(f"Duplicate records removed:   {duplicates_removed}")
    print("\nRating Distribution:")
    for rating_val, count in rating_dist.items():
        pct = (count / total_books) * 100
        print(f"  {rating_val} Star(s): {count} ({pct:.1f}%)")
    print("\nAvailability Distribution:")
    for status, count in avail_dist.items():
        pct = (count / total_books) * 100
        print(f"  {status}: {count} ({pct:.1f}%)")
    print("=" * 65)

    return {
        "total_books": total_books,
        "avg_price": round(avg_price, 2),
        "min_price": round(min_price, 2),
        "max_price": round(max_price, 2),
        "median_price": round(median_price, 2),
        "rating_distribution": rating_dist,
        "availability_distribution": avail_dist,
        "total_missing": total_missing,
        "duplicates_removed": duplicates_removed,
    }


def main() -> None:
    """Execute the full Step 3 data inspection, cleaning, saving, and validation pipeline."""
    raw_df = load_data(RAW_DATA_PATH)
    inspect_data(raw_df)

    cleaned_df, cleaning_info = clean_data(raw_df)
    print("\nCleaning Actions Summary:")
    print(f"  Rows dropped due to missing essentials: {cleaning_info['rows_dropped_missing']}")
    print(f"  Duplicate records removed (by URL):     {cleaning_info['duplicates_removed']}")
    print(f"  Cleaned dataset shape:                  {cleaning_info['cleaned_shape']}")

    saved_path = save_cleaned_data(cleaned_df, CLEANED_DATA_PATH)
    print(f"  Saved cleaned dataset to:               {saved_path}")

    validation_results = validate_data(saved_path)
    failed = [r for r in validation_results if r["Status"] != "PASS"]
    if failed:
        raise RuntimeError(f"Validation failed for {len(failed)} check(s): {failed}")

    # Re-load saved CSV to confirm the summary matches the persisted file exactly
    persisted_df = pd.read_csv(saved_path, encoding="utf-8")
    generate_summary(persisted_df, duplicates_removed=cleaning_info["duplicates_removed"])


if __name__ == "__main__":
    main()
