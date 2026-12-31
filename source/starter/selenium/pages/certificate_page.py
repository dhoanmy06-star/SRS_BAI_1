from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC


class CertificatePage:
    FORM = (By.CSS_SELECTOR, '[data-testid="certificate-request-form"]')
    ROWS = (By.CSS_SELECTOR, '[data-testid="request-row"]')
    SUCCESS = (By.CSS_SELECTOR, '[data-testid="success-message"]')
    ERROR = (By.CSS_SELECTOR, '[data-testid="error-message"]')
    SUBMIT = (By.CSS_SELECTOR, '[data-testid="submit-request"]')

    def __init__(self, driver, base_url="http://127.0.0.1:8000"):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, 15)

    def open(self):
        self.driver.get(f"{self.base_url}/certificates")
        self.wait.until(
            EC.visibility_of_element_located(self.FORM)
        )

    def get_request_ids(self):
        rows = self.driver.find_elements(*self.ROWS)
        return {
            row.get_attribute("data-request-id")
            for row in rows
        }

    def fill_form(
        self,
        certificate_type,
        purpose,
        quantity,
        email,
        delivery_method="email"
    ):
        Select(
            self.driver.find_element(By.NAME, "certificate_type")
        ).select_by_value(certificate_type)

        Select(
            self.driver.find_element(By.NAME, "purpose")
        ).select_by_value(purpose)

        quantity_input = self.driver.find_element(By.NAME, "quantity")
        quantity_input.clear()
        quantity_input.send_keys(str(quantity))

        email_input = self.driver.find_element(By.NAME, "contact_email")
        email_input.clear()
        email_input.send_keys(email)

        delivery = self.driver.find_element(
            By.CSS_SELECTOR,
            f'input[name="delivery_method"][value="{delivery_method}"]'
        )

        if not delivery.is_selected():
            delivery.send_keys(Keys.SPACE)

        confirm = self.driver.find_element(
            By.NAME, "confirm_information"
        )

        if not confirm.is_selected():
            confirm.send_keys(Keys.SPACE)

    def submit(self):
        button = self.wait.until(
            EC.element_to_be_clickable(self.SUBMIT)
        )
        button.send_keys(Keys.ENTER)

    def wait_success(self):
        return self.wait.until(
            EC.visibility_of_element_located(self.SUCCESS)
        )

    def wait_error(self):
        return self.wait.until(
            EC.visibility_of_element_located(self.ERROR)
        )

    def get_new_rows(self, old_ids):
        rows = self.driver.find_elements(*self.ROWS)
        return [
            row for row in rows
            if row.get_attribute("data-request-id") not in old_ids
        ]