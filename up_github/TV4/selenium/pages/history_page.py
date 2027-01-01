from selenium.webdriver.common.by import By

from pages.base import BasePage

CSS = By.CSS_SELECTOR


class HistoryPage(BasePage):
    """Lich su va huy yeu cau tai /certificates."""

    def open_page(self):
        return self.open("/certificates")

    def rows(self):
        self.open_page()
        return [{
            "id": r.get_attribute("data-request-id"),
            "code": r.find_element(CSS, "[data-testid=request-code]").text,
            "type": r.find_element(CSS, "[data-testid=request-certificate-type]").text,
            "status": r.get_attribute("data-status"),
            "label": r.find_element(CSS, "[data-testid=request-status]").text,
            "cells": [c.text.strip() for c in r.find_elements(By.TAG_NAME, "td")][:8],
        } for r in self.d.find_elements(CSS, "[data-testid=request-row]")]

    def result_code(self):
        """Ma ket qua (CERT_...) cua thong bao dang hien."""
        els = self.d.find_elements(CSS, "[data-testid=success-message], [data-testid=error-message]")
        return els[0].get_attribute("data-code") if els and els[0].is_displayed() else None

    def open_cancel_dialog(self, request_id):
        self.open_page()
        btn = self.d.find_element(
            CSS, f"[data-request-id='{request_id}'] [data-testid=cancel-request-button]")
        self.d.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'instant'})", btn)
        btn.click()
        modal = self.d.find_element(CSS, "[data-testid=cancel-confirmation-modal]")
        self.wait(lambda _: modal.is_displayed())
        return modal

    def cancel(self, request_id):
        modal = self.open_cancel_dialog(request_id)
        self.submit_and_wait(modal.find_element(By.TAG_NAME, "form"),
                             button=modal.find_element(CSS, "[data-testid=confirm-cancel-button]"))
