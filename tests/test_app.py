import os
import time

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8082")


@pytest.fixture
def driver():
    opts = Options()
    opts.binary_location = "/usr/bin/chromium"
    for a in ["--headless=new", "--no-sandbox",
              "--disable-dev-shm-usage", "--window-size=1280,800"]:
        opts.add_argument(a)
    d = webdriver.Chrome(service=Service("/usr/bin/chromedriver"),
                         options=opts)
    d.get(BASE_URL)
    yield d
    d.quit()


def add_note(driver, text):
    driver.find_element(By.ID, "note").send_keys(text)
    driver.find_element(By.ID, "add-btn").click()


def note_texts(driver):
    items = driver.find_elements(By.CSS_SELECTOR, "li.note-item")
    return [i.text for i in items]


def test_title_and_heading(driver):
    assert "Notes App" in driver.title
    assert "Notes App" in driver.find_element(By.ID, "heading").text


def test_add_note_appears_on_page(driver):
    text = "note-" + str(int(time.time()))
    add_note(driver, text)
    assert text in note_texts(driver)
    os.makedirs("reports", exist_ok=True)
    driver.save_screenshot("reports/screenshot.png")


def test_note_is_stored_in_database(driver):
    text = "db-" + str(int(time.time()))
    add_note(driver, text)
    driver.get(BASE_URL)
    assert text in note_texts(driver)
