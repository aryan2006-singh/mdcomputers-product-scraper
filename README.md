# MDComputers Product Scraper

Scrapes product listings from [mdcomputers.in](https://mdcomputers.in) search results for a given search term.

For each product it extracts:

- Name
- Price (current/offer price)
- MRP (original price, if discounted)
- Discount percentage
- Product URL
- Image URL
- Product ID

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
python scraper.py "external harddrive"
```

By default this scrapes **all** result pages and writes to `products.csv`. Options:

```bash
python scraper.py "external harddrive" --pages 1 --output results.csv --delay 1.5
```

| Flag | Description | Default |
|---|---|---|
| `-p`, `--pages` | Number of result pages to scrape (`0` = all) | `0` |
| `-o`, `--output` | Output CSV path | `products.csv` |
| `-d`, `--delay` | Delay in seconds between page requests | `1.0` |

## Example

```
$ python scraper.py "external harddrive" --pages 1
Searching MDComputers.in for: 'external harddrive'
Found 20 product(s). Saved to products.csv

- EK-Loop Connect - External USB Cable (1M) | Price: ₹550 (MRP: ₹1,299, -58%) | https://mdcomputers.in/product/ek-loop-connect-external-usb-cable
...
```

## Notes

- Requires a browser-like `User-Agent` header to get past Cloudflare — already set in the script.
- Only targets `route=product/search`, which is allowed by mdcomputers.in's `robots.txt`.
- Built with `requests` + `BeautifulSoup` since the search results are rendered server-side (no JS execution needed).
