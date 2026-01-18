"""
BeautifulSoup Parser for brain.com.ua
"""

import pprint
import re

from load_django import *  # noqa: F403
from parser_app.models import Product
import requests
from bs4 import BeautifulSoup

headers = {
    "User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:126.0) Gecko/20100101 Firefox/126.0",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8",
    "Referer": "https://www.google.com/",
    "Connection": "keep-alive",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache",
    "Upgrade-Insecure-Requests": "1",
    "DNT": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "same-origin",
    "Sec-Fetch-User": "?1",
    "TE": "Trailers",
}

url = "https://brain.com.ua/ukr/Mobilniy_telefon_Apple_iPhone_16_Pro_Max_256GB_Black_Titanium-p1145443.html"


product = {}


def run_parser():
    r = requests.get(url, headers=headers)

    html_content = r.text.replace("&nbsp;", " ").replace("\xa0", " ")

    clean_html = re.sub(r"\s+", " ", html_content)

    soup = BeautifulSoup(clean_html, "html.parser")

    try:
        product["title"] = soup.find("h1", class_="desktop-only-title").text.strip()
    except AttributeError:
        product["title"] = None

    try:
        product["code"] = soup.find("span", class_="br-pr-code-val").text.strip()
    except AttributeError:
        product["code"] = None

    try:
        manufacturer_span = soup.find("span", string=re.compile("Виробник"))
        product["manufacturer"] = manufacturer_span.find_next_sibling(
            "span"
        ).text.strip()
    except AttributeError:
        product["manufacturer"] = None

    try:
        color_span = soup.find("span", string=re.compile("Колір"))
        product["color"] = color_span.find_next_sibling("span").text.strip()
    except AttributeError:
        product["color"] = None

    try:
        memory_span = soup.find("span", string=re.compile("Вбудована пам'ять"))
        product["memory"] = memory_span.find_next_sibling("span").text.strip()
    except AttributeError:
        product["memory"] = None

    try:
        prices_wrappers_div = soup.find("div", class_="br-pr-price main-price-block")

        old_price_div = prices_wrappers_div.find("div", class_="br-pr-op")
        current_price_div = prices_wrappers_div.find("div", class_="br-pr-np")
        if old_price_div:
            product["regular_price"] = int(
                old_price_div.find("div", class_="price-wrapper")
                .find("span")
                .text.strip()
                .replace(" ", "")
            )
            product["sale_price"] = int(
                current_price_div.find("div", class_="price-wrapper")
                .find("span")
                .text.strip()
                .replace(" ", "")
            )
        else:
            product["regular_price"] = int(
                current_price_div.find("div", class_="price-wrapper")
                .find("span")
                .text.strip()
                .replace(" ", "")
            )
            product["sale_price"] = None

    except AttributeError:
        product["regular_price"] = None
        product["sale_price"] = None

    try:
        screen_diagonal_span = soup.find("span", string=re.compile("Діагональ екрану"))
        product["screen_diagonal"] = screen_diagonal_span.find_next_sibling(
            "span"
        ).text.strip()
    except AttributeError:
        product["screen_diagonal"] = None

    try:
        screen_resolution_span = soup.find(
            "span", string=re.compile("Роздільна здатність екрану")
        )
        product["screen_resolution"] = screen_resolution_span.find_next_sibling(
            "span"
        ).text.strip()
    except AttributeError:
        product["screen_resolution"] = None

    try:
        product["review_count"] = int(
            soup.find("a", class_="reviews-count").find("span").text.strip()
        )
    except (AttributeError, ValueError):
        product["review_count"] = None

    image_list = []
    try:
        gallery_div = soup.find("div", class_="br-prs-f series-pictures-block")

        if gallery_div:
            img_tags = gallery_div.find_all("img")
            for img in img_tags:
                img_url = img.get("src")
                if img_url:
                    image_list.append(img_url)
    except AttributeError:
        pass
    product["images"] = image_list

    specs_dict = {}
    try:
        char_items = soup.find_all("div", class_="br-pr-chr-item")

        for item in char_items:
            rows = item.find_all("div")

            for row in rows:
                spans = row.find_all("span", recursive=False)

                if len(spans) == 2:
                    key = spans[0].text.strip()
                    raw_value = spans[1].text.strip()

                    value = " ".join(raw_value.split())

                    if key and value:
                        specs_dict[key] = value

    except AttributeError:
        pass
    product["specs"] = specs_dict

    pprint.pprint(product)

    Product.objects.update_or_create(
        unique_id=product["code"],
        defaults={
            "product_title": product["title"],
            "product_code": product["code"],
            "product_manufacturer": product["manufacturer"],
            "product_color": product["color"],
            "product_memory": product["memory"],
            "product_regular_price": product["regular_price"],
            "product_sale_price": product["sale_price"],
            "product_screen_diagonal": product["screen_diagonal"],
            "product_screen_resolution": product["screen_resolution"],
            "product_review_count": product["review_count"],
            "product_images": product["images"],
            "product_specs": product["specs"],
            "json_full": product,
        },
    )


run_parser()
