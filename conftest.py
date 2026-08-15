import os
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.safari.options import Options as SafariOptions
from selenium.common.exceptions import WebDriverException
from dotenv import load_dotenv

load_dotenv()

LT_USERNAME = os.getenv("LT_USERNAME") or os.getenv("TESTMUAI_USERNAME") or ""
LT_ACCESS_KEY = os.getenv("LT_ACCESS_KEY") or os.getenv("TESTMUAI_ACCESS_KEY") or ""
LT_GRID_URL = os.getenv("LT_GRID_URL") or os.getenv("TESTMUAI_GRID_URL") or "hub.lambdatest.com"
LT_GRID_PROTOCOL = (os.getenv("LT_GRID_PROTOCOL") or "http").lower()
EXECUTION_MODE = os.getenv("EXECUTION_MODE", "local").lower()

BROWSER_CAPABILITIES = [
    {
        "browserName": "Chrome",
        "platformName": "Windows 10",
        "browserVersion": "latest",
        "mark": "chrome_windows",
    },
    {
    "browserName": "Safari",
    "platformName": "macOS Sequoia",
    "browserVersion": "latest",
    "mark": "safari_macos",
}
]


def build_lt_options(capability: dict, test_name: str) -> dict:
    return {
        "username": LT_USERNAME,
        "accessKey": LT_ACCESS_KEY,
        "build": "Selenium 101 Assignment - Build",
        "name": test_name,
        "projectName": "Selenium 101 Certification",
        "project": "Selenium 101 Certification",
        "network": True,
        "video": True,
        "visual": True,
        "console": True,
        "w3c": True,
        "selenium_version": "4.25.0",
        "timezone": "UTC",
        "resolution": "1920x1080",
        "platform": capability["platformName"],
        "browserName": capability["browserName"],
        "version": capability["browserVersion"],
        "plugin": "python-python-pytest",
    }


def get_local_driver(capability: dict):
    from selenium.webdriver.chrome.service import Service as ChromeService

    try:
        from webdriver_manager.chrome import ChromeDriverManager

        service = ChromeService(ChromeDriverManager().install())
    except Exception:
        service = None

    browser = capability["browserName"].lower()
    if browser == "chrome":
        options = ChromeOptions()
        options.add_argument("--start-maximized")
        options.add_argument("--disable-notifications")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        if service:
            return webdriver.Chrome(service=service, options=options)
        return webdriver.Chrome(options=options)
    raise ValueError(f"Local execution only supports Chrome. Got: {browser}")


def get_remote_driver(capability: dict, test_name: str):
    if not LT_USERNAME or not LT_ACCESS_KEY:
        raise RuntimeError(
            "EXECUTION_MODE=remote requires LT_USERNAME and LT_ACCESS_KEY env vars. "
            "Create a .env file (copy from .env.example) or set them in your terminal."
        )

    browser_lower = capability["browserName"].lower()
    if browser_lower == "safari":
        options = SafariOptions()
    else:
        options = ChromeOptions()

    options.browser_version = capability["browserVersion"]
    options.platform_name = capability["platformName"]

    lt_options = build_lt_options(capability, test_name)
    options.set_capability("LT:Options", lt_options)
    options.set_capability("testmuai:options", lt_options)

    remote_url = f"{LT_GRID_PROTOCOL}://{LT_USERNAME}:{LT_ACCESS_KEY}@{LT_GRID_URL}/wd/hub"
    return webdriver.Remote(command_executor=remote_url, options=options)


def pytest_generate_tests(metafunc):
    if "driver" not in metafunc.fixturenames:
        return

    marks = {mark.name for mark in metafunc.definition.iter_markers()}
    browser_marks = {c["mark"] for c in BROWSER_CAPABILITIES}
    selected_caps = []
    for cap in BROWSER_CAPABILITIES:
        if cap["mark"] in marks or not (marks & browser_marks):
            selected_caps.append(cap)
    if not selected_caps:
        selected_caps = list(BROWSER_CAPABILITIES)

    if EXECUTION_MODE != "remote":
        selected_caps = [c for c in selected_caps if c["browserName"].lower() == "chrome"]
        if not selected_caps:
            selected_caps = [BROWSER_CAPABILITIES[0]]

    ids = [
        f"{c['platformName']} {c['browserName']} {c['browserVersion']}" for c in selected_caps
    ]
    metafunc.parametrize("capability", selected_caps, ids=ids, indirect=True)


@pytest.fixture(scope="function")
def capability(request):
    return request.param


@pytest.fixture(scope="function")
def driver(request, capability):
    test_name = request.node.nodeid
    if EXECUTION_MODE == "remote":
        web_driver = get_remote_driver(capability, test_name)
    else:
        web_driver = get_local_driver(capability)

    try:
        web_driver.maximize_window()
    except WebDriverException:
        pass

    yield web_driver

    passed = True
    rep_call = getattr(request.node, "rep_call", None)
    if rep_call is not None:
        passed = rep_call.passed
    status = "passed" if passed else "failed"

    if EXECUTION_MODE == "remote":
        try:
            web_driver.execute_script(f"lambda-status={status};")
        except Exception:
            try:
                web_driver.execute_script(f'lambdatest_executor_status = "{status}";')
            except Exception:
                pass
            try:
                web_driver.execute_script(f'testmuai_executor_status = "{status}";')
            except Exception:
                pass

    try:
        web_driver.quit()
    except Exception:
        pass


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)
