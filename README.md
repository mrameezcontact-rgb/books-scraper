# Books to Scrape Web Scraper

A Python script that scrapes book details across all 50 catalogue pages of [Books to Scrape](https://books.toscrape.com/) and saves the collected records into a CSV file (`all_books.csv`).

## What It Collects

For each book (`article.product_pod`), the script extracts:

- **Title** — full book title from `h3 > a[title]`
- **Price** — listed price text from `p.price_color`
- **Rating** — star rating word (such as `Three`, `Four`, or `Five`) from the second class on the first `<p>` tag

Across pages `1` through `50`, this saves 1,000 book rows to `all_books.csv` without an index column.

## Tech Stack

- Python 3
- [Requests](https://readthedocs.io) for HTTP requests (with a 20-second timeout and status checks)
- [BeautifulSoup 4](https://crummy.com) (`html.parser`) for HTML parsing
- [Pandas](https://pydata.org) for building the DataFrame and exporting to CSV

## Installation

1. Clone this repository:

   ```bash
   git clone https://github.com
   cd books-scraper
   ```

2. Install the required packages:

   ```bash
   pip install requests beautifulsoup4 pandas
   ```

## Usage

Run the script from your project folder:

```bash
python scraper.py
```

Progress prints for each page (`Page 1 has been scraped...` through page 50), and the output is written to `all_books.csv` in the same folder.

## Output Columns

| Column | Description | Example |
| :--- | :--- | :--- |
| `Title` | Full title of the book | `A Light in the Attic` |
| `Price` | Displayed price string | `£51.77` |
| `Rating` | Word rating from CSS class | `Three` |

## Notes

- Built for learning and practice against the public scraping sandbox at `books.toscrape.com`.
- In the final `print()` line of the script, the message mentions `'all books.csv'` with a space, while the actual file created on disk is `all_books.csv` with an underscore.
