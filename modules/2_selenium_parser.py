"""
Selenium Parser for brain.com.ua
"""

import random

from selenium.webdriver.support.wait import WebDriverWait

from load_django import *  # noqa: F403
from parser_app.models import Product

from selenium import webdriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from time import sleep
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException

import pprint

url = "https://brain.com.ua/"


def get_url(driver, url):
    driver.get(url)
    sleep(2)


def get_product_page(driver):
    """
    Search for a product and navigate to first product detail page.
    """
    search_input = driver.find_element(
        By.XPATH,
        '//input[contains(@class, "quick-search-input")][following-sibling::input[@class="search-button-first-form"]]',
    )
    search_input.send_keys("Apple iPhone 15 128GB Black")
    search_button = driver.find_element(
        By.XPATH, '//input[@class="search-button-first-form"]'
    )
    search_button.click()

    products_tab_div = WebDriverWait(driver, random.uniform(3.5, 5.5)).until(
        EC.presence_of_element_located(
            (By.XPATH, '//div[contains(@class, "tab-content-wrapper")]')
        )
    )
    products_divs = products_tab_div.find_elements(
        By.XPATH, '//div[contains(@class, "br-pcg-product-wrapper")]'
    )
    if products_divs:
        first_product = products_divs[0]
        product_link = first_product.find_element(
            By.XPATH, '//div[contains(@class, "br-pp-img br-pp-img-grid")]'
        )
        product_link.click()


def get_product_data(driver):
    """
    Extract all product data from the current product page.
    """
    product = {}

    try:
        title_element = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located(
                (By.XPATH, '//h1[contains(@class, "desktop-only-title")]')
            )
        )
        product["title"] = title_element.text.strip()
    except NoSuchElementException:
        product["title"] = None

    try:
        code_element = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located(
                (By.XPATH, '//span[contains(@class, "br-pr-code-val")]')
            )
        )
        code_element.get_attribute("textContent")
        product["code"] = code_element.get_attribute("textContent").strip()

    except NoSuchElementException:
        product["code"] = None

    try:
        manufacturer_span = driver.find_element(
            By.XPATH, '//span[contains(text(), "Виробник")]'
        )
        manufacturer_value = manufacturer_span.find_element(
            By.XPATH, "following-sibling::span"
        )
        product["manufacturer"] = manufacturer_value.get_attribute(
            "textContent"
        ).strip()
    except NoSuchElementException:
        product["manufacturer"] = None

    try:
        color_span = driver.find_element(By.XPATH, '//span[contains(text(), "Колір")]')
        color_value = color_span.find_element(By.XPATH, "following-sibling::span")
        product["color"] = color_value.get_attribute("textContent").strip()
    except NoSuchElementException:
        product["color"] = None

    try:
        memory_span = driver.find_element(
            By.XPATH, '//span[contains(text(), "Вбудована пам\'ять")]'
        )
        memory_value = memory_span.find_element(By.XPATH, "following-sibling::span")
        product["memory"] = memory_value.get_attribute("textContent").strip()
    except NoSuchElementException:
        product["memory"] = None

    try:
        prices_wrapper_div = driver.find_element(
            By.XPATH, '//div[contains(@class, "br-pr-price main-price-block")]'
        )

        try:
            old_price_div = prices_wrapper_div.find_element(
                By.XPATH, './/div[contains(@class, "br-pr-op")]'
            )
            current_price_div = prices_wrapper_div.find_element(
                By.XPATH, './/div[contains(@class, "br-pr-np")]'
            )

            old_price_span = old_price_div.find_element(
                By.XPATH, './/div[contains(@class, "price-wrapper")]/span'
            )
            current_price_span = current_price_div.find_element(
                By.XPATH, './/div[contains(@class, "price-wrapper")]/span'
            )

            product["regular_price"] = int(
                old_price_span.get_attribute("textContent").strip().replace(" ", "")
            )
            product["sale_price"] = int(
                current_price_span.get_attribute("textContent").strip().replace(" ", "")
            )
        except NoSuchElementException:
            current_price_div = prices_wrapper_div.find_element(
                By.XPATH, './/div[contains(@class, "br-pr-np")]'
            )
            current_price_span = current_price_div.find_element(
                By.XPATH, './/div[contains(@class, "price-wrapper")]/span'
            )

            product["regular_price"] = int(
                current_price_span.get_attribute("textContent").strip().replace(" ", "")
            )
            product["sale_price"] = None
    except NoSuchElementException:
        product["regular_price"] = None
        product["sale_price"] = None

    try:
        screen_diagonal_span = driver.find_element(
            By.XPATH, '//span[contains(text(), "Діагональ екрану")]'
        )
        screen_diagonal_value = screen_diagonal_span.find_element(
            By.XPATH, "following-sibling::span"
        )
        product["screen_diagonal"] = screen_diagonal_value.get_attribute(
            "textContent"
        ).strip()
    except NoSuchElementException:
        product["screen_diagonal"] = None

    try:
        screen_resolution_span = driver.find_element(
            By.XPATH, '//span[contains(text(), "Роздільна здатність екрану")]'
        )
        screen_resolution_value = screen_resolution_span.find_element(
            By.XPATH, "following-sibling::span"
        )
        product["screen_resolution"] = screen_resolution_value.get_attribute(
            "textContent"
        ).strip()
    except NoSuchElementException:
        product["screen_resolution"] = None

    try:
        review_count_element = driver.find_element(
            By.XPATH, '//a[contains(@class, "reviews-count")]/span'
        )
        product["review_count"] = int(review_count_element.get_attribute("textContent"))
    except (NoSuchElementException, ValueError):
        product["review_count"] = None

    image_list = []

    gallery_divs = driver.find_elements(
        By.XPATH, '//div[contains(@class, "series-pictures-block")]'
    )

    for gallery in gallery_divs:
        images = gallery.find_elements(By.XPATH, ".//img")

        for img in images:
            src = img.get_attribute("src")
            alt_text = img.get_attribute("alt")

            if src and alt_text:
                if alt_text.strip() == product["title"]:
                    image_list.append(src.strip())

    product["images"] = image_list

    # specs
    specs_dict = {}
    try:
        try:
            button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable(
                    (
                        By.XPATH,
                        '//button[contains(@class, "br-prs-button")][span[contains(text(), "Всі характеристики")]]',
                    )
                )
            )
            button.click()
        except NoSuchElementException:
            pass

        rows = driver.find_elements(
            By.XPATH, '//div[contains(@class, "br-pr-chr-item")]//div[count(span)=2]'
        )

        for row in rows:
            key = row.find_element(By.XPATH, "./span[1]").text.strip()
            value = row.find_element(By.XPATH, "./span[2]").text.strip()

            if key and value:
                specs_dict[key] = value
    except NoSuchElementException:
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


if __name__ == "__main__":
    chrome_options = webdriver.ChromeOptions()
    chrome_options.add_argument("--start-maximized")
    driver = webdriver.Chrome(
        options=chrome_options, service=ChromeService(ChromeDriverManager().install())
    )
    get_url(driver, "https://brain.com.ua/")
    get_product_page(driver)
    get_product_data(driver)
    driver.quit()
