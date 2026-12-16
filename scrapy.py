import json
from pathlib import Path
import time
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
import pandas as pd

BASE_URL = "https://books.toscrape.com/catalogue/"
CSV_FILE = "all_books.csv"
PROGRESS_FILE = "progress.json"
TOTAL_PAGES = 50


def load_last_completed_page() -> int:
    """Load the last successfully scraped page number from the progress file."""
    progress_path = Path(PROGRESS_FILE)
    if progress_path.exists() and progress_path.stat().st_size > 0:
        try:
            data = json.loads(progress_path.read_text(encoding="utf-8"))
            return int(data.get("last_completed_page", 0))
        except (json.JSONDecodeError, ValueError, TypeError):
            return 0
    return 0


def save_last_completed_page(page_num: int) -> None:
    """Save the latest completed page number to the progress file."""
    Path(PROGRESS_FILE).write_text(
        json.dumps({"last_completed_page": page_num}),
        encoding="utf-8"
    )


# Load existing data safely if the CSV file exists and is not empty
books_data = []
csv_path = Path(CSV_FILE)
if csv_path.exists() and csv_path.stat().st_size > 0:
    try:
        existing_df = pd.read_csv(CSV_FILE)
        books_data = existing_df.to_dict("records")
        print(f"Loaded {len(books_data)} existing records from '{CSV_FILE}'.")
    except pd.errors.EmptyDataError:
        print("CSV file is empty. Starting with a fresh dataset.")

last_page = load_last_completed_page()
start_page = last_page + 1

if start_page > TOTAL_PAGES:
    print(f"All {TOTAL_PAGES} pages have already been scraped!")
else:
    print(f"Starting scraping from page {start_page}...")

    try:
        for page in range(start_page, TOTAL_PAGES + 1):
            url = f"{BASE_URL}page-{page}.html"
            response = requests.get(url, timeout=20)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            books = soup.find_all("article", class_="product_pod")

            for book in books:
                # 1. Title
                title = book.h3.a["title"].strip()

                # 2. Price
                price_tag = book.find("p", class_="price_color")
                price = price_tag.text.strip() if price_tag else "N/A"

                # 3. Availability (In stock / Out of stock)
                availability_tag = book.find("p", class_="instock availability")
                availability = (
                    availability_tag.get_text(strip=True)
                    if availability_tag
                    else "Unknown"
                )

                # 4. Star Rating
                rating_tag = book.find("p", class_="star-rating")
                rating = (
                    rating_tag["class"][1]
                    if rating_tag and len(rating_tag.get("class", [])) > 1
                    else "No Rating"
                )

                # 5. Full Product Detail Page Link
                relative_link = book.h3.a.get("href", "")
                product_link = urljoin(url, relative_link)

                books_data.append({
                    "Title": title,
                    "Price": price,
                    "Availability": availability,
                    "Rating": rating,
                    "Product_Link": product_link
                })

            # Save CSV first, then update progress so interrupted writes never skip a page
            df = pd.DataFrame(books_data).drop_duplicates(subset=["Product_Link"])
            df.to_csv(CSV_FILE, index=False)
            save_last_completed_page(page)

            print(f"Page {page} scraped and saved ({len(df)} total books).")
            time.sleep(0.5)

    except requests.exceptions.RequestException as e:
        print(f"\nNetwork or HTTP error occurred: {e}")
        print(f"Last completed page: {load_last_completed_page()}. Run the script again to resume.")

    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")
        print(f"Last completed page: {load_last_completed_page()}.")

    finally:
        if books_data:
            final_df = pd.DataFrame(books_data).drop_duplicates(subset=["Product_Link"])
            final_df.to_csv(CSV_FILE, index=False)
            print(f"\nSafely stored {len(final_df)} books in '{CSV_FILE}'.")
        else:
            print("\nNo data was scraped.")