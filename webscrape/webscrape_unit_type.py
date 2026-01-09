#!/usr/bin/env python3
from __future__ import annotations

import argparse
import time
from dataclasses import dataclass
from typing import List, Optional, Set
from urllib.parse import urljoin, urlencode

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout


BASE_URL = "https://www.hipflat.co.th/en/condo-for-rent/bangkok"


@dataclass(frozen=True)
class ListingLink:
    url: str
    title: Optional[str] = None


def build_page_url(base_url: str, page: int) -> str:
    if page <= 1:
        return base_url
    return base_url + ("&" if "?" in base_url else "?") + urlencode({"page": page})


def extract_listing_links(html: str, base_url: str) -> List[ListingLink]:
    soup = BeautifulSoup(html, "lxml")

    root = soup.select_one('div.listings[data-test="listings-serp"]')
    anchors = root.select("div.snippet a[href]") if root else soup.select("div.snippet a[href]")

    out: List[ListingLink] = []
    seen: Set[str] = set()

    for a in anchors:
        href = (a.get("href") or "").strip()
        if not href:
            continue
        abs_url = urljoin(base_url, href)

        # Keep only ad pages
        if "/ads/" not in abs_url:
            continue
        if abs_url in seen:
            continue
        seen.add(abs_url)

        title = (a.get("title") or "").strip() or None
        out.append(ListingLink(url=abs_url, title=title))

    return out


def scrape_pages(base_url: str, pages: int, sleep_s: float, headless: bool) -> List[ListingLink]:
    results: List[ListingLink] = []
    seen: Set[str] = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)

        for pageno in range(1, pages + 1):
            url = build_page_url(base_url, pageno)
            print(f"[page {pageno}] GET {url}")

            # NEW: create a fresh context + page per pageno
            context = browser.new_context(
                locale="en-US",
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
                viewport={"width": 1280, "height": 800},
            )
            page = context.new_page()

            try:
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_selector('div.listings[data-test="listings-serp"]', timeout=60000)
            except PWTimeout:
                print(f"  ! timeout waiting for listings on page {pageno}, continuing...")

            html = page.content()
            links = extract_listing_links(html, base_url)

            # Close context every iteration (even if blocked)
            context.close()

            if not links:
                print(f"  ! no links found on page {pageno} (markup changed or blocked). stopping.")
                break

            new_count = 0
            for li in links:
                if li.url in seen:
                    continue
                seen.add(li.url)
                results.append(li)
                new_count += 1

            print(f"  +{new_count} new links (total {len(results)})")
            time.sleep(sleep_s)

        browser.close()

    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=BASE_URL)
    ap.add_argument("--pages", type=int, default=5)
    ap.add_argument("--sleep", type=float, default=10.0)
    ap.add_argument("--out", default="urls.txt")
    ap.add_argument("--headed", action="store_true", help="Run with a visible browser window (debug)")
    args = ap.parse_args()

    items = scrape_pages(args.url, args.pages, args.sleep, headless=(not args.headed))

    # Print only links (and titles if present)
    for it in items:
        if it.title:
            print(f"{it.url}\t{it.title}")
        else:
            print(it.url)

    # Save
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            for it in items:
                f.write(it.url + "\n")
        print(f"[saved] {args.out} ({len(items)} urls)")


if __name__ == "__main__":
    main()
