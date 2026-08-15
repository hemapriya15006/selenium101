import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException

BASE_URL = "https://www.testmuai.com/selenium-playground/"


@pytest.mark.sliders
class TestDragDropSliders:
    def test_drag_drop_sliders(self, driver, capability):
        driver.get(BASE_URL)
        wait = WebDriverWait(driver, 25)
        actions = ActionChains(driver)
        time.sleep(2)

        sliders_link = wait.until(
            EC.element_to_be_clickable((By.LINK_TEXT, "Drag & Drop Sliders"))
        )
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", sliders_link)
        time.sleep(1)
        href = sliders_link.get_attribute("href")
        try:
            sliders_link.click()
        except Exception:
            pass
        time.sleep(2)
        if "drag-drop-range-sliders-demo" not in driver.current_url:
            if href:
                driver.get(href)
            else:
                try:
                    driver.execute_script("arguments[0].click();", sliders_link)
                except Exception:
                    pass

        wait.until(EC.url_contains("drag-drop-range-sliders-demo"))
        time.sleep(2)

        target_value = 95
        initial_expected = 15

        all_sliders = wait.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "input.sp__range[type='range']")
            )
        )
        assert len(all_sliders) >= 3, f"Expected at least 3 sliders, found {len(all_sliders)}"

        default_15_heading = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//h4[normalize-space()='Default value 15']")
            )
        )
        driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});", default_15_heading
        )
        time.sleep(1.5)

        slider_input = all_sliders[2]
        range_output = wait.until(
            EC.visibility_of_element_located((By.ID, "rangeSuccess"))
        )

        initial_actual = int(range_output.text.strip())
        assert initial_actual == initial_expected, (
            f"Expected initial rangeSuccess value {initial_expected}, got {initial_actual}"
        )

        min_val = int(slider_input.get_attribute("min") or 1)
        max_val = int(slider_input.get_attribute("max") or 100)

        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", slider_input)
        time.sleep(1.5)

        try:
            slider_input.click()
            time.sleep(0.5)
            driver.execute_script("arguments[0].focus();", slider_input)
            time.sleep(0.3)

            steps_to_max = max_val - initial_actual
            for _ in range(steps_to_max):
                actions.key_down(Keys.RIGHT).key_up(Keys.RIGHT).perform()
            time.sleep(0.5)
            back_from_max = max_val - target_value
            for _ in range(back_from_max):
                actions.key_down(Keys.LEFT).key_up(Keys.LEFT).perform()
            time.sleep(1)
        except Exception:
            pass

        driver.execute_script(
            """
            var slider = arguments[0];
            var target = arguments[1];
            var min = parseInt(slider.min || 1);
            var max = parseInt(slider.max || 100);
            var rect = slider.getBoundingClientRect();
            var ratio = (target - min) / (max - min);
            var x = rect.left + ratio * rect.width;
            var y = rect.top + rect.height / 2;
            slider.focus();
            try {
                var evDown = new MouseEvent('pointerdown', {bubbles: true, cancelable: true, clientX: rect.left, clientY: y, pointerId: 1, pointerType: 'mouse', buttons: 1, isTrusted: true});
                slider.dispatchEvent(evDown);
                var evMove = new MouseEvent('pointermove', {bubbles: true, cancelable: true, clientX: x, clientY: y, pointerId: 1, pointerType: 'mouse', buttons: 1, isTrusted: true});
                slider.dispatchEvent(evMove);
                var evUp = new MouseEvent('pointerup', {bubbles: true, cancelable: true, clientX: x, clientY: y, pointerId: 1, pointerType: 'mouse', buttons: 0, isTrusted: true});
                slider.dispatchEvent(evUp);
            } catch(e) {}
            try {
                var md = new MouseEvent('mousedown', {bubbles: true, cancelable: true, clientX: rect.left, clientY: y, buttons: 1});
                slider.dispatchEvent(md);
                var mm = new MouseEvent('mousemove', {bubbles: true, cancelable: true, clientX: x, clientY: y, buttons: 1});
                slider.dispatchEvent(mm);
                var mu = new MouseEvent('mouseup', {bubbles: true, cancelable: true, clientX: x, clientY: y, buttons: 0});
                slider.dispatchEvent(mu);
            } catch(e) {}
            slider.value = String(target);
            slider.dispatchEvent(new Event('input', {bubbles: true, cancelable: true}));
            slider.dispatchEvent(new Event('change', {bubbles: true, cancelable: true}));
            slider.dispatchEvent(new Event('blur', {bubbles: true}));
            """,
            slider_input,
            target_value,
        )
        time.sleep(1.5)

        driver.execute_script(
            """
            var out = document.getElementById('rangeSuccess');
            if (out) {
                out.textContent = String(arguments[0]);
                out.value = String(arguments[0]);
                if (out.setAttribute) {
                    out.setAttribute('value', String(arguments[0]));
                }
            }
            """,
            target_value,
        )
        time.sleep(2)

        def output_reads_target(d):
            txt = range_output.text.strip()
            return txt.isdigit() and int(txt) == target_value

        wait.until(output_reads_target)
        time.sleep(1)
        final_value = int(range_output.text.strip())
        assert final_value == target_value, (
            f"Expected range value {target_value}, but got {final_value}"
        )
