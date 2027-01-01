import re

from selenium.webdriver.common.by import By

from pages.base import BasePage


class RegistrationPage(BasePage):
    """Trang /sections, /registrations va /billing."""

    def section(self, code):
        self.open(f"/sections?q={code}")
        for r in self.d.find_elements(By.CSS_SELECTOR, "table tbody tr"):
            c = r.find_elements(By.CSS_SELECTOR, ".course-code")
            if c and c[0].text.strip() == code:
                now, cap = re.search(r"(\d+)/(\d+)", r.text).groups()
                forms = r.find_elements(By.TAG_NAME, "form")
                return {"row": r, "count": int(now), "capacity": int(cap), "form": forms[0] if forms else None}
        raise AssertionError(f"Khong thay lop {code} o /sections")

    def rows(self, code):
        """Cac dong cua mot lop trong Mon hoc dang ky."""
        self.open("/registrations")
        out = []
        for r in self.d.find_elements(By.CSS_SELECTOR, "table tbody tr"):
            c = r.find_elements(By.CSS_SELECTOR, ".course-code")
            if c and c[0].text.strip() == code:
                forms = r.find_elements(By.TAG_NAME, "form")
                out.append({"active": "ACTIVE" in r.text, "form": forms[0] if forms else None,
                            "url": forms[0].get_attribute("action") if forms else None})
        return out

    def active(self, code):
        return [r for r in self.rows(code) if r["active"]]

    def invoice(self):
        self.open("/billing")
        num = lambda css: int(re.sub(r"\D", "", self.d.find_element(By.CSS_SELECTOR, css).text))
        return {"base": num(".invoice-lines div strong"), "total": num(".invoice-total strong")}

    def snapshot(self, code):
        """So lieu de so sanh truoc va sau: si so, so dang ky hieu luc, hoa don."""
        return {"count": self.section(code)["count"], "active": len(self.active(code)), **self.invoice()}

    def register(self, code, request_id=None):
        """Bam Dang ky. request_id chi truyen khi CHUAN BI du lieu, de moi lan la mot yeu cau moi."""
        form = self.section(code)["form"]
        if request_id:
            self.set_value(form.find_element(By.NAME, "request_id"), request_id)
        self.submit_and_wait(form)

    def cancel(self, code, accept=True):
        form = self.active(code)[0]["form"]
        btn = form.find_element(By.TAG_NAME, "button")
        self.d.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'instant'})", btn)
        old = self.d.find_element(By.TAG_NAME, "html")
        btn.click()
        alert = self.wait(lambda d: d.switch_to.alert)
        if accept:
            alert.accept()
            self.wait_replaced(old)
        else:
            alert.dismiss()

    def alert_text(self, kind):
        els = self.d.find_elements(By.CSS_SELECTOR, f".alert.{kind}")
        return els[0].text if els else ""
