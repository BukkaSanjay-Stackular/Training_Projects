#!/usr/bin/env python3
"""
Web scraper that fetches news headlines from a news website.
Uses requests and BeautifulSoup to scrape headlines, links, and timestamps.
Saves results to a text file.

Usage:
    python news_scraper.py [url] [--output filename.txt]

If no URL is provided, it defaults to Hacker News (https://news.ycombinator.com).
"""

import argparse
import sys
from datetime import datetime

import requests
from bs4 import BeautifulSoup


def scrape_hacker_news(url="https://news.ycombinator.com"):
    """Scrape headlines from Hacker News."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error fetching {url}: {e}", file=sys.stderr)
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    headlines = []

    # Hacker News stores story titles in span.titleline > a
    title_tags = soup.select("span.titleline > a")
    # Subtext contains metadata like score, user, time
    subtext_tags = soup.select("td.subtext")

    for i, tag in enumerate(title_tags):
        title = tag.get_text(strip=True)
        link = tag.get("href", "")
        # Make relative URLs absolute
        if link.startswith("item?"):
            link = f"https://news.ycombinator.com/{link}"

        metadata = ""
        if i < len(subtext_tags):
            # Extract score and time from subtext
            subtext = subtext_tags[i].get_text(strip=True, separator=" | ")
            metadata = subtext

        headlines.append({
            "title": title,
            "link": link,
            "metadata": metadata
        })

    return headlines


def scrape_general_news(url):
    """Attempt to scrape general news sites by looking for common headline patterns."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error fetching {url}: {e}", file=sys.stderr)
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    headlines = []

    # Common headline selectors
    selectors = [
        "h1", "h2", "h3",
        ".headline", ".title", ".article-title",
        "[class*='headline']", "[class*='title']",
        "article h2", "article h3",
    ]

    seen_titles = set()
    for selector in selectors:
        tags = soup.select(selector)
        for tag in tags:
            text = tag.get_text(strip=True)
            if text and len(text) > 10 and text not in seen_titles:
                seen_titles.add(text)
                link_tag = tag.find("a")
                link = link_tag.get("href", "") if link_tag else ""
                if link and not link.startswith("http"):
                    # Make relative URLs absolute
                    from urllib.parse import urljoin
                    link = urljoin(url, link)
                headlines.append({
                    "title": text,
                    "link": link,
                    "metadata": ""
                })

        if len(headlines) >= 20:
            break

    return headlines[:20]


def save_to_file(headlines, output_file=None):
    """Save headlines to a text file."""
    if not output_file:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"headlines_{timestamp}.txt"

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(f"News Headlines - Scraped on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 60 + "\n\n")
        for i, item in enumerate(headlines, 1):
            f.write(f"{i}. {item['title']}\n")
            if item['link']:
                f.write(f"   Link: {item['link']}\n")
            if item['metadata']:
                f.write(f"   {item['metadata']}\n")
            f.write("\n")

    return output_file


def main():
    parser = argparse.ArgumentParser(description="Scrape news headlines from websites.")
    parser.add_argument("url", nargs="?", default="https://news.ycombinator.com",
                        help="URL to scrape (default: Hacker News)")
    parser.add_argument("--output", "-o", default=None,
                        help="Output filename (default: headlines_TIMESTAMP.txt)")

    args = parser.parse_args()

    print(f"Scraping headlines from: {args.url}")

    # Use appropriate scraper based on URL
    if "news.ycombinator.com" in args.url or "ycombinator.com" in args.url:
        headlines = scrape_hacker_news(args.url)
    else:
        headlines = scrape_general_news(args.url)

    if not headlines:
        print("No headlines found or error occurred.", file=sys.stderr)
        sys.exit(1)

    output_file = save_to_file(headlines, args.output)
    print(f"\nFound {len(headlines)} headlines.")
    print(f"Results saved to: {output_file}")

    # Also print to console
    print("\n--- Headlines ---")
    for i, item in enumerate(headlines[:10], 1):
        print(f"{i}. {item['title']}")
        if item['link']:
            print(f"   Link: {item['link']}")


if __name__ == "__main__":
    main()