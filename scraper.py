#!/usr/bin/env python3
"""Scrape product details from MDComputers.in search results for a given search term."""

import argparse
import csv
import re
import sys
import time
from dataclasses import asdict, dataclass

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://mdcomputers.in/"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
}


@dataclass
class Product:
    name: str
    price: str
    mrp: str
    discount: str
    url: str
    image: str
    product_id: str


def fetch_page(search_term: str, page: int, session: requests.Session) -> str:
    params = {"route": "product/search", "search": search_term}
    if page > 1:
        params["page"] = page
    resp = session.get(BASE_URL, params=params, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.text


def parse_products(html: str) -> list[Product]:
    soup = BeautifulSoup(html, "html.parser")
    products = []

    for card in soup.select(".retrinapro-productlist-all_products_design"):
        title_tag = card.select_one("h3.product-entities-title a")
        if not title_tag:
            continue
        name = title_tag.get_text(strip=True)
        url = title_tag.get("href", "")

        img_tag = card.select_one("img")
        image = img_tag.get("src", "") if img_tag else ""

        amounts = [a.get_text(strip=True) for a in card.select(".price .amount")]
        if len(amounts) >= 2:
            mrp, price = amounts[0], amounts[1]
        elif amounts:
            mrp, price = "", amounts[0]
        else:
            mrp, price = "", ""

        discount_tag = card.select_one(".onsale.product-label")
        discount = discount_tag.get_text(strip=True) if discount_tag else ""

        product_id = ""
        cart_button = card.select_one("[onclick*='cart.add']")
        if cart_button:
            match = re.search(r"cart\.add\('(\d+)'\)", cart_button.get("onclick", ""))
            if match:
                product_id = match.group(1)

        products.append(Product(name, price, mrp, discount, url, image, product_id))

    return products


def get_total_pages(html: str) -> int:
    soup = BeautifulSoup(html, "html.parser")
    page_numbers = [
        int(tag.get_text(strip=True))
        for tag in soup.select(".pagination .page-link")
        if tag.get_text(strip=True).isdigit()
    ]
    return max(page_numbers) if page_numbers else 1


def scrape(search_term: str, max_pages: int, delay: float) -> list[Product]:
    session = requests.Session()

    html = fetch_page(search_term, 1, session)
    total_pages = get_total_pages(html)
    pages_to_fetch = total_pages if max_pages <= 0 else min(max_pages, total_pages)

    all_products = parse_products(html)
    for page in range(2, pages_to_fetch + 1):
        time.sleep(delay)
        html = fetch_page(search_term, page, session)
        all_products.extend(parse_products(html))

    return all_products


def save_csv(products: list[Product], path: str) -> None:
    fieldnames = ["name", "price", "mrp", "discount", "url", "image", "product_id"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for product in products:
            writer.writerow(asdict(product))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scrape product details from MDComputers.in for a search term."
    )
    parser.add_argument("search", help="Search term, e.g. 'external harddrive'")
    parser.add_argument(
        "-p", "--pages", type=int, default=0,
        help="Number of result pages to scrape (default: 0 = all available pages)",
    )
    parser.add_argument(
        "-o", "--output", default="products.csv", help="Output CSV file path"
    )
    parser.add_argument(
        "-d", "--delay", type=float, default=1.0,
        help="Delay in seconds between page requests (default: 1.0)",
    )
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print(f"Searching MDComputers.in for: {args.search!r}")
    try:
        products = scrape(args.search, args.pages, args.delay)
    except requests.RequestException as exc:
        print(f"Request failed: {exc}", file=sys.stderr)
        sys.exit(1)

    if not products:
        print("No products found.")
        return

    save_csv(products, args.output)
    print(f"Found {len(products)} product(s). Saved to {args.output}\n")

    for product in products:
        print(
            f"- {product.name} | Price: {product.price} "
            f"(MRP: {product.mrp or 'N/A'}, {product.discount or 'no discount'}) | {product.url}"
        )


if __name__ == "__main__":
    main()
