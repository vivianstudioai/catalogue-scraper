#!/usr/bin/env python3
"""Scrape a public product catalogue into CSV and Excel.

Demo target: books.toscrape.com, a sandbox site built for scraping practice.
Usage: python scrape_books.py --pages 50 --delay 0.2 --out books
"""
import argparse, re, time
import requests, pandas as pd
from bs4 import BeautifulSoup

BASE = "https://books.toscrape.com/catalogue/"
RATING = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

def parse_page(html):
    soup = BeautifulSoup(html, "lxml")
    rows = []
    for item in soup.select("article.product_pod"):
        link = item.h3.a
        rating = RATING.get(item.select_one("p.star-rating")["class"][1], None)
        price = float(re.sub(r"[^0-9.]", "", item.select_one(".price_color").text))
        rows.append({
            "title": link["title"],
            "price_gbp": price,
            "rating": rating,
            "in_stock": "In stock" in item.select_one(".availability").text,
            "url": BASE + link["href"].replace("../", ""),
        })
    return rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=50)
    ap.add_argument("--delay", type=float, default=0.2, help="seconds between requests")
    ap.add_argument("--out", default="books")
    a = ap.parse_args()
    s = requests.Session()
    s.headers["User-Agent"] = "catalogue-scraper-demo/1.0"
    data = []
    for p in range(1, a.pages + 1):
        r = s.get(f"{BASE}page-{p}.html", timeout=20)
        if r.status_code == 404:
            break
        r.raise_for_status()
        rows = parse_page(r.text)
        data += rows
        print(f"page {p:>2}: {len(rows)} books (total {len(data)})")
        time.sleep(a.delay)
    df = pd.DataFrame(data).drop_duplicates("url")
    df.to_csv(f"{a.out}.csv", index=False)
    df.to_excel(f"{a.out}.xlsx", index=False)
    print(f"saved {len(df)} rows -> {a.out}.csv, {a.out}.xlsx")
    print(f"average price: GBP {df.price_gbp.mean():.2f} | 5-star titles: {(df.rating==5).sum()}")

if __name__ == "__main__":
    main()
