"""Page Object: moi selector nam o day, file test chi mo ta nghiep vu."""
import re

from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


class Page:
    def __init__(self, driver, base, wait):
        self.d, self.base, self.wait_s = driver, base.rstrip("/"), wait

    def open(self, path):
        self.d.get(self.base + path)
        return self

    def path(self):
        return self.d.execute_script("return location.pathname")

    def click_and_wait(self, element):
        """Bam roi cho TRANG MOI tai xong (khong dung time.sleep)."""
        old = self.d.find_element(By.TAG_NAME, "html")
        self.d.execute_script("arguments[0].scrollIntoView({block:'center',behavior:'instant'})", element)
        element.click()

        def replaced(_):
            try:
                old.is_enabled()
                return False
            except WebDriverException:
                return True
        w = WebDriverWait(self.d, self.wait_s)
        w.until(replaced)
        w.until(lambda d: d.execute_script("return document.readyState") == "complete")


class LoginPage(Page):
    def login(self, user, password):
        self.open("/login")
        self.d.find_element(By.CSS_SELECTOR, "[data-testid=login-username]").send_keys(user)
        self.d.find_element(By.CSS_SELECTOR, "[data-testid=login-password]").send_keys(password)
        self.click_and_wait(self.d.find_element(By.CSS_SELECTOR, "[data-testid=login-submit]"))
        assert self.path() == "/dashboard", "Dang nhap that bai"


class SectionsPage(Page):
    def search(self, keyword):
        """Go tu khoa va bam nut Tim kiem nhu nguoi dung."""
        self.open("/sections")
        self.d.find_element(By.NAME, "q").send_keys(keyword)
        self.click_and_wait(self.d.find_element(By.CSS_SELECTOR, ".search-form button[type=submit]"))

    def clear_filter(self):
        self.click_and_wait(self.d.find_element(By.LINK_TEXT, "Xóa lọc"))

    def codes(self):
        return [e.text.strip() for e in self.d.find_elements(By.CSS_SELECTOR, "tbody .course-code")]

    def all_codes(self, total_expected):
        """Gom ma lop qua tat ca cac trang (10 lop/trang)."""
        found = []
        for page in range(1, (total_expected - 1) // 10 + 2):
            self.open(f"/sections?page={page}")
            found += self.codes()
        return found

    def total(self):
        return int(re.match(r"\d+", self.d.find_element(By.CSS_SELECTOR, ".panel-head h2").text).group())

    def headers(self):
        return [e.get_attribute("textContent").strip()
                for e in self.d.find_elements(By.CSS_SELECTOR, "thead th")]

    def row(self, code):
        for tr in self.d.find_elements(By.CSS_SELECTOR, "tbody tr"):
            c = tr.find_elements(By.CSS_SELECTOR, ".course-code")
            if c and c[0].text.strip() == code:
                return tr
        raise AssertionError(f"Khong thay lop {code} (web va test co dung chung database?)")

    def info(self, code):
        tr = self.row(code)
        now, cap = map(int, re.search(r"(\d+)/(\d+)", tr.text).groups())
        btn = tr.find_elements(By.CSS_SELECTOR, "form button")
        return {"si_so": now, "suc_chua": cap,
                "trang_thai": tr.find_element(By.CSS_SELECTOR, ".badge").text.strip(),
                "nut": None if not btn else ("bam_duoc" if btn[0].is_enabled() else "bi_khoa")}

    def button(self, code):
        return self.row(code).find_element(By.CSS_SELECTOR, "form button")

    def unlock(self, code):
        """Bo thuoc tinh disabled: gia lap nguoi dung sua HTML bang DevTools."""
        btn = self.button(code)
        self.d.execute_script("arguments[0].removeAttribute('disabled')", btn)
        return btn

    def alert(self, kind):
        els = self.d.find_elements(By.CSS_SELECTOR, f".alert-{kind}")
        return " ".join(els[0].text.split()) if els else ""
