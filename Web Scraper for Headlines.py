import requests
from bs4 import BeautifulSoup
import json
import csv
import time
import argparse
from urllib.parse import urljoin
import sys


# default news website (used if no URL is given)
DEFAULT_URL = "https://timesofindia.indiatimes.com/us"


def fetch_headlines(url, keyword=None):
    data = []

    try:
        print("Connecting to:", url)

        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        links = soup.find_all("a")

        for link in links:
            title = link.get_text().strip()
            href = link.get("href")

            if not title or not href:
                continue

            full_url = urljoin(url, href)

            if keyword:
                if keyword.lower() not in title.lower():
                    continue

            data.append({
                "title": title,
                "url": full_url
            })

        return data

    except requests.exceptions.RequestException as err:
        print("Error while fetching data:", err)
        sys.exit(1)


def save_json(data, filename):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)
    print("Data saved in JSON file.")


def save_csv(data, filename):
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["title", "url"])
        writer.writeheader()
        writer.writerows(data)
    print("Data saved in CSV file.")


if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="News Headlines Scraper")

    # URL is now optional
    parser.add_argument("-u", "--url",
                        help="News website URL (optional)")

    parser.add_argument("-k", "--keyword",
                        help="Optional keyword to filter headlines")

    parser.add_argument("-o", "--output",
                        help="Output file name (optional)")

    parser.add_argument("--format",
                        choices=["json", "csv"],
                        default="json",
                        help="Choose output format")

    args = parser.parse_args()

    # use provided URL or default
    url_to_use = args.url if args.url else DEFAULT_URL

    headlines = fetch_headlines(url_to_use, args.keyword)

    print("\nTotal headlines found:", len(headlines))
    print("-" * 40)

    for item in headlines[:10]:
        print(item["title"])
        print(item["url"])
        print("-" * 40)

    if args.output:
        if args.format == "json":
            save_json(headlines, args.output)
        else:
            save_csv(headlines, args.output)

    time.sleep(2)