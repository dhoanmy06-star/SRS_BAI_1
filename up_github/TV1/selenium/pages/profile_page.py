from selenium.webdriver.common.by import By

import locators
from pages.base import BasePage


class ProfilePage(BasePage):
    FIELDS = tuple(locators.PROFILE)

    def open_profile(self, query=""):
        return self.open("/profile" + query)

    @property
    def form(self):
        for css in (locators.PROFILE["address"], locators.PROFILE["email"]):
            found = self.d.find_elements(By.CSS_SELECTOR, css)
            if found:
                return found[0].find_element(By.XPATH, "./ancestor::form")
        raise AssertionError("Khong tim thay form ho so, doi chieu selenium/locators.py")

    def _els(self, key):
        els = self.form.find_elements(By.CSS_SELECTOR, locators.PROFILE[key])
        assert els, f"Khong tim thay truong {key}, sua selenium/locators.py"
        return els

    def get(self, key):
        els = self._els(key)
        if els[0].get_attribute("type") == "radio":
            return next((e.get_attribute("value") for e in els if e.is_selected()), "")
        return els[0].get_property("value")

    def set(self, key, value):
        els = self._els(key)
        if els[0].get_attribute("type") == "radio":
            self.d.execute_script("arguments[0].click()", next(e for e in els if e.get_attribute("value") == value))
        else:
            self.set_value(els[0], value)

    def values(self):
        """Gia tri DA LUU: luon tai lai trang truoc khi doc."""
        self.open_profile()
        return {k: self.get(k) for k in self.FIELDS}

    def save(self, extra=None, **changes):
        self.open_profile()
        self.relax_client_validation(self.form)
        for k, v in changes.items():
            self.set(k, v)
        for name, value in (extra or {}).items():
            for el in self.form.find_elements(By.NAME, name):
                self.d.execute_script("arguments[0].remove()", el)
            self.add_hidden(self.form, name, value)
        self.submit_and_wait(self.form)

    def shown(self):
        """Toan bo chu va gia tri o nhap tren trang."""
        vals = self.d.execute_script(
            "return [...document.querySelectorAll('input:not([type=hidden]),select,textarea')]"
            ".map(e => e.tagName === 'SELECT' && e.selectedOptions[0] ? e.selectedOptions[0].text : e.value).join('\\n')")
        return self.text() + "\n" + vals

    def success_shown(self):
        return "thành công" in self.text().lower()
