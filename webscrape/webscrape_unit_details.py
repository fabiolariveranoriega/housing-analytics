#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import re
import time
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout


def clean_text(s: str) -> str:
    s = re.sub(r"\s+", " ", s or "").strip()
    return s


def soup_text(el) -> str:
    return clean_text(el.get_text(" ", strip=True)) if el else ""


def first_text(soup: BeautifulSoup, selectors: List[str]) -> str:
    for sel in selectors:
        el = soup.select_one(sel)
        t = soup_text(el)
        if t:
            return t
    return ""


def all_texts(soup: BeautifulSoup, selector: str) -> List[str]:
    return [clean_text(x.get_text(" ", strip=True)) for x in soup.select(selector) if clean_text(x.get_text(" ", strip=True))]


def kv_from_list_items(items: List[str]) -> Dict[str, str]:
    """
    Try to parse strings like:
      'Bedrooms 2' or 'Bedrooms: 2'
      'Floor 11' or 'Completed 2017'
    into key/value.
    """
    out: Dict[str, str] = {}
    for it in items:
        if ":" in it:
            k, v = it.split(":", 1)
        else:
            # split last token as value if it looks numeric-ish
            parts = it.split()
            if len(parts) >= 2 and re.search(r"\d", parts[-1]):
                k, v = " ".join(parts[:-1]), parts[-1]
            else:
                # can't parse -> store as flag
                out[it] = "true"
                continue
        out[clean_text(k).lower()] = clean_text(v)
    return out


@dataclass
class ListingRecord:
    url: str

    rent_price: str = ""

    bedrooms: str = ""
    bathrooms: str = ""
    size_sqm: str = ""
    floor: str = ""
    completed: str = ""

    features_amenities: str = ""  # semicolon-joined
    date_listed: str = ""
    furnished: str = ""

    location: str = ""


from bs4 import BeautifulSoup
import re

def clean_text(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "")).strip()

def get_text(el) -> str:
    return clean_text(el.get_text(" ", strip=True)) if el else ""

def find_value_by_label_in_price_operation(soup: BeautifulSoup, label_text: str) -> str:
    """
    Inside .price__operation, find span.label == label_text,
    then return the associated span.value in the same logical row/container.
    """

    # Normalize target
    target = clean_text(label_text).lower()

    # Search every label under price__operation
    for label in soup.select(".price__operation-type span.label"):
        if clean_text(label.get_text()).lower() != target:
            continue

        # 1) Best: find a row-ish ancestor and query within it
        row = label.find_parent(["li", "div", "section", "article"])
        if row:
            val = row.select_one("span.value")
            if val and get_text(val):
                return get_text(val)

        # 2) Common: value is AFTER the label somewhere nearby
        val = label.find_next("span", class_="value")
        if val and get_text(val):
            return get_text(val)

        # 3) Fallback: go up to the whole price__operation block and try to pair label->value by proximity
        op = label.find_parent(class_="price__operation")
        if op:
            # If there are multiple label/value pairs, try to match by index
            labels = op.select("span.label")
            values = op.select("span.value")
            if values:
                try:
                    idx = [clean_text(x.get_text()).lower() for x in labels].index(target)
                    if idx < len(values) and get_text(values[idx]):
                        return get_text(values[idx])
                except ValueError:
                    pass

            # Last resort: first value in price__operation
            val = op.select_one("span.value")
            if val and get_text(val):
                return get_text(val)

    return ""


def parse_characteristics(soup: BeautifulSoup) -> dict:
    """
    From:
      <section class="characteristics">
        <div class="bedroom"><span class="data">1</span>...</div>
        <div class="bathroom"><span class="data">1</span>...</div>
        <div class="size"><span class="data">31 m²</span>...</div>
        <div class="floor">...</div>
        <div class="completed">...</div>
      </section>
    """
    out = {"bedrooms": "", "bathrooms": "", "size": "", "floor": "", "completed": ""}
    sec = soup.select_one("section.characteristics")
    if not sec:
        return out

    def grab(cls: str) -> str:
        el = sec.select_one(f"div.{cls} span.data")
        return get_text(el)

    out["bedrooms"] = grab("bedroom")
    out["bathrooms"] = grab("bathroom")
    out["size"] = grab("size")
    out["floor"] = grab("floor")
    out["completed"] = grab("completed")
    return out

def parse_listing(html: str, url: str) -> dict:
    soup = BeautifulSoup(html, "lxml")

    rent_price = find_value_by_label_in_price_operation(soup, "Rent price")
    if not rent_price:
        op = soup.select_one(".price__operation")
        if op:
            print("[DEBUG price__operation text]", op.get_text(" ", strip=True)[:400])
        else:
            print("[DEBUG] no .price__operation found on page")
    ch = parse_characteristics(soup)

    # Features / amenities
    features = [clean_text(li.get_text(" ", strip=True)) for li in soup.select("ul.features__list li")]
    features = [f for f in features if f]
    features_joined = "; ".join(features)
    
    def find_basic_information_value(soup: BeautifulSoup, name_text: str) -> str:
        """
        Parse:
        <ul class="basic-information__list">
            <li ...>
            <span class="basic-information__list__item__name">Date Listed</span>
            <span class="basic-information__list__item__value">May 02, 2023</span>
            </li>
        </ul>
        """
        target = clean_text(name_text).lower()

        for li in soup.select("ul.basic-information__list li"):
            name_el = li.select_one("span.basic-information__list__item__name")
            val_el  = li.select_one("span.basic-information__list__item__value")
            if not name_el or not val_el:
                continue

            name = clean_text(name_el.get_text()).lower()
            if name == target:
                return clean_text(val_el.get_text(" ", strip=True))

        return ""

    date_listed = find_basic_information_value(soup, "Date Listed")
    furnished   = find_basic_information_value(soup, "Furnished")

    # Location
    def find_project_detail_value(soup: BeautifulSoup, name_text: str) -> str:
        """
        Parse:
        <li class="project-details__content__list__item">
            <span class="project-details__content__list__item__name">Location:</span>
            <span class="project-details__content__list__item__value">Watthana, Bangkok</span>
        </li>
        """
        target = clean_text(name_text).lower().rstrip(":")

        for li in soup.select("li.project-details__content__list__item"):
            name_el = li.select_one("span.project-details__content__list__item__name")
            val_el  = li.select_one("span.project-details__content__list__item__value")

            if not name_el or not val_el:
                continue

            name = clean_text(name_el.get_text()).lower().rstrip(":")
            if name == target:
                return clean_text(val_el.get_text(" ", strip=True))

        return ""
    
    def find_location_from_span(soup: BeautifulSoup) -> str:
        """
        Parse:
        <span class="location">Khlong Toei, Bangkok</span>
        """
        el = soup.select_one("span.location")
        return clean_text(el.get_text(" ", strip=True)) if el else ""

    location = find_location_from_span(soup)
    if not location:
        location = find_project_detail_value(soup, "Location")
        
    if location:
        district, province = location.split(",")
        district = district.strip()
        province = province.strip()
    else:
        district, province = "", ""


    return {
        "url": url,
        "rent_price": rent_price,
        "bedrooms": ch["bedrooms"],
        "bathrooms": ch["bathrooms"],
        "size": ch["size"],
        "floor": ch["floor"],
        "completed": ch["completed"],
        "features_amenities": features_joined,
        "date_listed": date_listed,
        "furnished": furnished,
        "district": district,
        "province": province
    }



def fetch_page_html(url: str, headless: bool, timeout_ms: int = 60000) -> str:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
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
            page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
            # wait for something “listing-like” to exist; if it times out we still parse content
            page.wait_for_timeout(1000)
        except PWTimeout:
            pass

        html = page.content()
        context.close()
        browser.close()
        return html


def read_urls(path: str) -> List[str]:
    out: List[str] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            u = line.strip()
            if u:
                out.append(u)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--urls", default="urls.txt", help="Text file with one URL per line")
    ap.add_argument("--out_csv", default="hipflat_listings.csv")
    ap.add_argument("--out_json", default="hipflat_listings.json")
    ap.add_argument("--sleep", type=float, default=2.0, help="Seconds between listings")
    ap.add_argument("--headed", action="store_true", help="Run with visible browser")
    ap.add_argument("--limit", type=int, default=0, help="Limit number of URLs (0 = no limit)")
    args = ap.parse_args()

    urls = read_urls(args.urls)
    if args.limit and args.limit > 0:
        urls = urls[: args.limit]

    records: List[ListingRecord] = []

    for i, url in enumerate(urls, start=1):
        print(f"[{i}/{len(urls)}] {url}")

        html = fetch_page_html(url, headless=(not args.headed))
        rec = parse_listing(html, url)
        records.append(rec)

        time.sleep(args.sleep)

    # Write CSV
    with open(args.out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        writer.writeheader()
        for r in records:
            writer.writerow(r)

    # Write JSON
    with open(args.out_json, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

    print(f"[saved] {args.out_csv}")
    print(f"[saved] {args.out_json}")


if __name__ == "__main__":
    main()
