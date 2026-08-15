import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "https://www.testmuai.com/selenium-playground/"


@pytest.mark.input_form
class TestInputFormSubmit:
    def test_input_form_submit(self, driver, capability):
        driver.get(BASE_URL)
        wait = WebDriverWait(driver, 25)
        time.sleep(2)

        input_form_link = wait.until(
            EC.element_to_be_clickable((By.LINK_TEXT, "Input Form Submit"))
        )
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", input_form_link)
        time.sleep(1)
        href = input_form_link.get_attribute("href")
        try:
            input_form_link.click()
        except Exception:
            pass
        time.sleep(2)
        if "input-form-demo" not in driver.current_url:
            if href:
                driver.get(href)
            else:
                try:
                    driver.execute_script("arguments[0].click();", input_form_link)
                except Exception:
                    pass

        wait.until(EC.url_contains("input-form-demo"))
        time.sleep(2)

        submit_btn = wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    "//button[contains(@class,'bg-lambda') and normalize-space()='Submit']",
                )
            )
        )
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", submit_btn)
        time.sleep(2)

        name_input = wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, "input#name[name='name'][placeholder='Name']")
            )
        )
        try:
            submit_btn.click()
        except Exception:
            pass
        time.sleep(1)
        validation_message = driver.execute_script(
            "return arguments[0].validationMessage;", name_input
        )
        if not validation_message:
            try:
                driver.execute_script("arguments[0].click();", submit_btn)
            except Exception:
                pass
        time.sleep(1)
        validation_message = driver.execute_script(
            "return arguments[0].validationMessage;", name_input
        )
        lower_msg = validation_message.lower() if validation_message else ""
        assert validation_message and "fill" in lower_msg and "field" in lower_msg, (
            f"Expected required-field error containing 'fill' and 'field', got: '{validation_message}'"
        )

        form_data = {
            "name": "John Doe",
            "email": "john.doe@example.com",
            "password": "SecurePass123!",
            "company": "TestMu AI Corp",
            "website": "https://www.testmuai.com",
            "city": "New York",
            "address_line1": "123 Broadway Ave",
            "address_line2": "Suite 456",
            "state": "NY",
            "zip": "10001",
        }

        def safe_fill(element, value):
            try:
                element.clear()
                time.sleep(0.2)
                element.send_keys(value)
            except Exception:
                pass
            time.sleep(0.3)
            actual = element.get_attribute("value")
            if actual != value:
                driver.execute_script(
                    "arguments[0].value = arguments[1]; "
                    "arguments[0].dispatchEvent(new Event('input', {bubbles:true})); "
                    "arguments[0].dispatchEvent(new Event('change', {bubbles:true}));",
                    element,
                    value
                )

        safe_fill(name_input, form_data["name"])

        email_input = driver.find_element(
            By.CSS_SELECTOR, "input#inputEmail4[name='email']"
        )
        safe_fill(email_input, form_data["email"])

        pwd_input = driver.find_element(
            By.CSS_SELECTOR, "input#inputPassword4[name='password']"
        )
        safe_fill(pwd_input, form_data["password"])

        company_input = driver.find_element(
            By.XPATH, "//input[@id='company' and @placeholder='Company']"
        )
        safe_fill(company_input, form_data["company"])

        website_input = driver.find_element(
            By.XPATH, "//input[@id='websitename' and @placeholder='Website']"
        )
        safe_fill(website_input, form_data["website"])

        country_select_el = wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, "select[name='country']")
            )
        )
        country_select = Select(country_select_el)
        time.sleep(0.5)
        try:
            country_select.select_by_visible_text("United States")
        except Exception:
            driver.execute_script(
                "var sel = arguments[0]; for(var i=0; i<sel.options.length; i++){ if(sel.options[i].text === 'United States'){ sel.selectedIndex = i; sel.dispatchEvent(new Event('change', {bubbles:true})); break; } }",
                country_select_el
            )
        time.sleep(1)

        city_input = driver.find_element(By.CSS_SELECTOR, "input#inputCity[name='city']")
        safe_fill(city_input, form_data["city"])

        addr1 = driver.find_element(
            By.CSS_SELECTOR, "input[name='address_line1']#inputAddress1"
        )
        safe_fill(addr1, form_data["address_line1"])

        addr2 = driver.find_element(
            By.CSS_SELECTOR, "input[name='address_line2']#inputAddress2"
        )
        safe_fill(addr2, form_data["address_line2"])

        state_input = driver.find_element(By.ID, "inputState")
        safe_fill(state_input, form_data["state"])

        zip_input = driver.find_element(By.CSS_SELECTOR, "input#inputZip[name='zip']")
        safe_fill(zip_input, form_data["zip"])

        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", submit_btn)
        time.sleep(2)
        try:
            submit_btn.click()
        except Exception:
            pass
        time.sleep(2)
        success_present = driver.find_elements(By.CSS_SELECTOR, "p.success-msg")
        if not success_present or not success_present[0].is_displayed():
            try:
                driver.execute_script("arguments[0].click();", submit_btn)
            except Exception:
                pass
        time.sleep(3)

        expected_success = "Thanks for contacting us, we will get back to you shortly."
        success_element = wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, "p.success-msg")
            )
        )
        time.sleep(1)
        displayed_success = success_element.text.strip()
        assert expected_success in displayed_success, (
            f"Expected success message was not displayed. Got: '{displayed_success}'"
        )
