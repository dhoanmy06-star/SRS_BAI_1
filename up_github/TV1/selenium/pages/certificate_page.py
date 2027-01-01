import pytest
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By

from pages.base import BasePage


class CertificatePage(BasePage):
    TYPES = ("enrollment", "transcript", "tuition")

    def open_page(self):
        return self.open("/certificates")

    @property
    def form(self):
        return self.d.find_element(By.XPATH, "//form[.//*[@value='enrollment']]")

    def choose(self, value):
        el = self.form.find_element(By.CSS_SELECTOR, f"[value='{value}']")
        if el.tag_name == "option":
            sel = el.find_element(By.XPATH, "./ancestor::select")
            self.set_value(sel, value)
        else:
            self.d.execute_script("arguments[0].click()", el)

    def fill_valid(self, cert_type, email):
        self.choose(cert_type)
        self.choose("student_loan")
        self.choose("office")
        f = self.form
        self.set_value(f.find_element(By.CSS_SELECTOR, "input[type=number], [name=quantity], [name=copies]"), "1")
        self.set_value(f.find_element(By.CSS_SELECTOR, "input[type=email], [name*=email]"), email)
        box = f.find_element(By.CSS_SELECTOR, "input[type=checkbox]")
        if not box.is_selected():
            self.d.execute_script("arguments[0].click()", box)

    def history_ids(self):
        """Ma yeu cau (cot dau tien) trong bang lich su."""
        out = []
        for row in self.d.find_elements(By.CSS_SELECTOR, "table tbody tr"):
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) >= 8:
                out.append(cells[0].text.strip())
        return out

    def create(self, email, extra=None):
        """Tao mot yeu cau hop le, thu lan luot cac loai giay chua co pending."""
        for t in self.TYPES:
            self.open_page()
            self.fill_valid(t, email)
            for name, value in (extra or {}).items():
                self.add_hidden(self.form, name, value)
            self.submit_and_wait(self.form)
            if "CERT_REQUEST_DUPLICATE" not in self.d.page_source:
                return t
        pytest.skip("BLOCKED: ca 3 loai giay deu dang pending, hay migrate:fresh --seed lai")

    def payload(self, email):
        """Lay action va du lieu form hop le, khong gui."""
        self.open_page()
        self.fill_valid("enrollment", email)
        return self.d.execute_script("""
            const f = arguments[0];
            return {action: f.action, data: [...new FormData(f).entries()].filter(e => e[0] !== '_token')};""",
            self.form)

    def post_raw(self, action, data):
        """Gui POST tu trinh duyet voi _token cua trang hien tai (dung cho khach)."""
        try:
            token = self.d.find_element(By.NAME, "_token").get_attribute("value")
        except NoSuchElementException:
            token = ""
        return self.d.execute_async_script("""
            const [action, data, token, done] = arguments;
            const b = new URLSearchParams(data); b.set('_token', token);
            fetch(action, {method: 'POST', body: b, credentials: 'same-origin'})
              .then(async r => done({status: r.status, path: new URL(r.url).pathname, body: await r.text()}))
              .catch(e => done({status: 0, path: '', body: String(e)}));""", action, data, token)
