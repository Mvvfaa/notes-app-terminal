"""End-to-end Selenium checks for login, notes, and the dashboard."""
import os
import sys
import time

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

if len(sys.argv) < 2:
    print("Usage: python selenium_test.py <base-url>")
    sys.exit(2)

BASE_URL = sys.argv[1].rstrip("/")

options = Options()
# Run with HEADED=1 to watch the browser
if not os.environ.get("HEADED"):
    options.add_argument("--headless=new")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--log-level=3")

checks_passed = True
driver = None


def run_check(name, check):
    """Report each assertion independently while allowing later checks to run."""
    global checks_passed
    try:
        check()
        print(f"PASS: {name}")
    except Exception as exc:
        checks_passed = False
        print(f"FAIL: {name} ({exc})")


def check_login_page():
    driver.get(f"{BASE_URL}/index.html")
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "login-btn"))
    )


def check_api():
    driver.get(f"{BASE_URL}/api/health")
    body = driver.find_element(By.TAG_NAME, "body").text
    assert '"database":"up"' in body.replace(" ", ""), f"Unexpected response: {body}"


def check_bad_login():
    driver.get(f"{BASE_URL}/index.html")
    driver.find_element(By.ID, "username").send_keys("admin")
    driver.find_element(By.ID, "password").send_keys("wrong-password")
    driver.find_element(By.ID, "login-btn").click()
    error = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.ID, "login-error"))
    )
    assert error.text, "The login error message was empty"


def check_valid_login():
    driver.get(f"{BASE_URL}/index.html")
    driver.find_element(By.ID, "username").send_keys("admin")
    driver.find_element(By.ID, "password").send_keys("admin123")
    driver.find_element(By.ID, "login-btn").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/dashboard.html"))
    heading = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "dashboard-title"))
    )
    assert heading.text == "Dashboard", f"Unexpected heading: {heading.text!r}"


note_title = f"Selenium note {int(time.time())}"


def check_create_note():
    driver.get(f"{BASE_URL}/notes.html")
    driver.find_element(By.ID, "note-title").send_keys(note_title)
    driver.find_element(By.ID, "note-category").send_keys("Study")
    driver.find_element(By.ID, "note-content").send_keys("Created by the Selenium test.")
    driver.find_element(By.ID, "add-note-btn").click()
    wait = WebDriverWait(driver, 10)
    wait.until(EC.text_to_be_present_in_element((By.ID, "notes-table"), note_title))
    flash_message = wait.until(
        EC.visibility_of_element_located((By.ID, "flash-message"))
    )
    assert "successfully" in flash_message.text.lower(), "Success message was not shown"


def check_dashboard_note():
    driver.find_element(By.ID, "nav-dashboard").click()
    wait = WebDriverWait(driver, 10)
    wait.until(EC.presence_of_element_located((By.ID, "recent-notes-table")))
    wait.until(
        EC.text_to_be_present_in_element((By.ID, "recent-notes-table"), note_title)
    )


def check_logout():
    driver.find_element(By.ID, "nav-logout").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/index.html"))
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "login-btn"))
    )

try:
    driver = webdriver.Chrome(options=options)
    run_check("login page loads and login button is present", check_login_page)
    run_check("frontend reaches backend API and database", check_api)
    run_check("wrong password displays login error", check_bad_login)
    run_check("admin login opens the dashboard", check_valid_login)
    run_check("notes form creates and displays a note", check_create_note)
    run_check("new note appears on the dashboard", check_dashboard_note)
    run_check("logout returns to the login page", check_logout)
except Exception as exc:
    checks_passed = False
    print(f"FAIL: could not start Chrome ({exc})")
finally:
    if driver is not None:
        driver.quit()

sys.exit(0 if checks_passed else 1)
