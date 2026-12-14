import requests
from bs4 import BeautifulSoup
import pandas as pd

books_data = []

# 1 to 50 pages run loop
for page in range(1, 51):
    url = f"https://books.toscrape.com/catalogue/page-{page}.html"
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    
    # finding all books on every page
    books = soup.find_all("article", class_="product_pod")
    
    for book in books:
        title = book.h3.a["title"]
        price = book.find("p", class_="price_color").text
        rating = book.p["class"][1]  # Example: Three, Four, Five
        
        books_data.append({
            "Title": title,
            "Price": price,
            "Rating": rating
        })
    print(f"Page {page} has been scraped...")

# Data save on Excel/CSV file
df = pd.DataFrame(books_data)
df.to_csv("all_books.csv", index=False)
print("Done! 1,000 books have been saved to 'all books.csv'")
