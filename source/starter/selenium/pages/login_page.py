from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class LoginPage:
    USERNAME = (By.CSS_SELECTOR, '[data-testid="login-username"]')
    PASSWORD = (By.CSS_SELECTOR, '[data-testid="login-password"]')
    SUBMIT = (By.CSS_SELECTOR, '[data-testid="login-submit"]')

    def __init__(self, driver, base_url="http://127.0.0.1:8000"):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, 15)

    def open(self):
        self.driver.get(f"{self.base_url}/login")
        self.wait.until(
            EC.visibility_of_element_located(self.USERNAME)
        )

    def login(self, username, password):
        username_input = self.wait.until(
            EC.visibility_of_element_located(self.USERNAME)
        )
        username_input.clear()
        username_input.send_keys(username)

        password_input = self.driver.find_element(*self.PASSWORD)
        password_input.clear()
        password_input.send_keys(password)

        self.driver.find_element(*self.SUBMIT).click()

        self.wait.until(EC.url_contains("/dashboard"))