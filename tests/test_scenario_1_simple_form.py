import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "https://www.testmuai.com/selenium-playground/"


@pytest.mark.simple_form
class TestSimpleFormDemo:
    def test_simple_form_demo(self, driver, capability):
        driver.get(BASE_URL)

        # Reduced timeout
        wait = WebDriverWait(driver, 15)
        time.sleep(1)

        simple_form_link = wait.until(
            EC.element_to_be_clickable((By.LINK_TEXT, "Simple Form Demo"))
        )

        driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            simple_form_link
        )

        time.sleep(0.5)

        href = simple_form_link.get_attribute("href")

        try:
            simple_form_link.click()
        except Exception:
            pass

        time.sleep(1)

        if "simple-form-demo" not in driver.current_url:
            if href:
                driver.get(href)
            else:
                try:
                    driver.execute_script(
                        "arguments[0].click();",
                        simple_form_link
                    )
                except Exception:
                    pass

        wait.until(EC.url_contains("simple-form-demo"))

        # Wait for page to fully load
        WebDriverWait(driver, 15).until(
            lambda d: d.execute_script(
                "return document.readyState"
            ) == "complete"
        )

        time.sleep(1)

        assert "simple-form-demo" in driver.current_url, (
            f"URL does not contain 'simple-form-demo'. "
            f"Current URL: {driver.current_url}"
        )

        message = "Welcome to TestMu AI"

        # Reduced from 60 seconds to 10 seconds
        enter_message_input = None
        long_wait = WebDriverWait(driver, 10)

        for selector_type, selector_value in [
            (By.CSS_SELECTOR, "input#user-message"),
            (By.ID, "user-message"),
            (By.CSS_SELECTOR, "input[placeholder='Please enter your Message']"),
            (By.XPATH, "//input[@id='user-message' and @type='text']"),
            (By.XPATH, "//input[@placeholder='Please enter your Message']"),
        ]:
            try:
                enter_message_input = long_wait.until(
                    EC.presence_of_element_located(
                        (selector_type, selector_value)
                    )
                )

                # Ensure the element is actually an input
                if enter_message_input.tag_name.lower() != "input":
                    enter_message_input = None
                    continue

                break

            except Exception:
                continue

        assert enter_message_input is not None, (
            "Could not locate message input field"
        )

        driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            enter_message_input
        )

        time.sleep(0.5)

        try:
            enter_message_input.clear()
            enter_message_input.send_keys(message)

        except Exception:
            driver.execute_script(
                "arguments[0].value = arguments[1]; "
                "arguments[0].dispatchEvent("
                "new Event('input', {bubbles:true}));",
                enter_message_input,
                message
            )

        time.sleep(0.5)

        get_checked_btn = wait.until(
            EC.element_to_be_clickable((By.ID, "showInput"))
        )

        driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            get_checked_btn
        )

        time.sleep(0.5)

        try:
            get_checked_btn.click()

        except Exception:
            driver.execute_script(
                "arguments[0].click();",
                get_checked_btn
            )

        time.sleep(1)

        your_message = wait.until(
            EC.presence_of_element_located((By.ID, "message"))
        )

        wait.until(
            lambda d: your_message.text.strip() != ""
        )

        displayed_text = your_message.text.strip()

        assert displayed_text == message, (
            f"Expected message '{message}', "
            f"but got '{displayed_text}'"
        )