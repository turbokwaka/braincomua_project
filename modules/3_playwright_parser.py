"""
Playwright Parser for brain.com.ua
"""

import re
import pprint
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from load_django import *  # noqa: F403
from parser_app.models import Product

url = "https://brain.com.ua/"


def get_text_or_none(page, xpath):
    locator = page.locator(xpath)
    if locator.count() > 0:
        return locator.first.text_content().strip()
    return None


def clean_text(text):
    """
    Clean text by removing non-breaking spaces and normalizing whitespace.
    Replaces \xa0 with regular spaces and collapses multiple spaces.
    """
    if not text:
        return None
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def get_product_page(page):
    """
    Search for a product and navigate to first product detail page.
    """
    search_input = page.locator(
        '//input[contains(@class, "quick-search-input")][following-sibling::input[@class="search-button-first-form"]]'
    )
    search_input.fill("Apple iPhone 15 128GB Black")

    page.locator('//input[@class="search-button-first-form"]').click()

    try:
        page.wait_for_selector(
            '//div[contains(@class, "tab-content-wrapper")]', timeout=10000
        )
    except PlaywrightTimeoutError:
        return

    products = page.locator('//div[contains(@class, "br-pcg-product-wrapper")]')
    if products.count() > 0:
        first_product = products.first
        first_product.locator(
            '//div[contains(@class, "br-pp-img br-pp-img-grid")]'
        ).click()
        page.wait_for_selector('//h1[contains(@class, "desktop-only-title")]')


def get_product_data(page):
    """
    Extract all product data from the current product page.
    """
    product = {}

    product["title"] = get_text_or_none(
        page, '//h1[contains(@class, "desktop-only-title")]'
    )
    product["code"] = get_text_or_none(
        page, '//span[contains(@class, "br-pr-code-val")]'
    )
    product["manufacturer"] = get_text_or_none(
        page, '//span[contains(text(), "Виробник")]/following-sibling::span'
    )
    product["color"] = get_text_or_none(
        page, '//span[contains(text(), "Колір")]/following-sibling::span'
    )
    product["memory"] = get_text_or_none(
        page, '//span[contains(text(), "Вбудована пам\'ять")]/following-sibling::span'
    )
    product["screen_diagonal"] = get_text_or_none(
        page, '//span[contains(text(), "Діагональ екрану")]/following-sibling::span'
    )
    product["screen_resolution"] = get_text_or_none(
        page,
        '//span[contains(text(), "Роздільна здатність екрану")]/following-sibling::span',
    )

    product["regular_price"] = None
    product["sale_price"] = None

    prices_wrapper = page.locator(
        '//div[contains(@class, "br-pr-price main-price-block")]'
    )

    if prices_wrapper.count() > 0:
        old_price_loc = prices_wrapper.locator(
            'xpath=.//div[contains(@class, "br-pr-op")]//div[contains(@class, "price-wrapper")]/span'
        )
        current_price_loc = prices_wrapper.locator(
            'xpath=.//div[contains(@class, "br-pr-np")]//div[contains(@class, "price-wrapper")]/span'
        )

        try:
            if old_price_loc.count() > 0:
                old_txt = old_price_loc.first.text_content().strip().replace(" ", "")
                curr_txt = (
                    current_price_loc.first.text_content().strip().replace(" ", "")
                )
                product["regular_price"] = int(old_txt)
                product["sale_price"] = int(curr_txt)
            elif current_price_loc.count() > 0:
                curr_txt = (
                    current_price_loc.first.text_content().strip().replace(" ", "")
                )
                product["regular_price"] = int(curr_txt)
        except ValueError:
            pass

    try:
        product_body = page.locator(
            '//div[contains(@class, "br-body br-body-product")]'
        )
        review_loc = product_body.locator(
            'xpath=.//a[contains(@class, "reviews-count")]/span'
        ).filter(visible=True)
        text = review_loc.text_content()
        product["review_count"] = int(text.strip())
    except (ValueError, PlaywrightTimeoutError):
        product["review_count"] = None

    image_list = []
    gallery_divs = page.locator(
        '//div[contains(@class, "series-pictures-block")]'
    ).all()

    for gallery in gallery_divs:
        images = gallery.locator("img").all()
        for img in images:
            src = img.get_attribute("src")
            alt_text = img.get_attribute("alt")

            if src and alt_text:
                if alt_text.strip() == product["title"]:
                    image_list.append(src)

    product["images"] = image_list

    specs_dict = {}
    button_xpath = '//button[contains(@class, "br-prs-button")][span[contains(text(), "Всі характеристики")]]'
    button = page.locator(button_xpath)

    if button.is_visible():
        button.click()
        page.wait_for_timeout(500)

    rows = page.locator(
        '//div[contains(@class, "br-pr-chr-item")]//div[count(span)=2]'
    ).all()

    for row in rows:
        raw_key = row.locator("span").nth(0).text_content()
        raw_val = row.locator("span").nth(1).text_content()

        key = clean_text(raw_key)
        val = clean_text(raw_val)

        if key and val:
            specs_dict[key] = val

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


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        page.goto("https://brain.com.ua/")
        get_product_page(page)
        get_product_data(page)

        browser.close()
