import pytest
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    def __init__(self, driver, base_url, timeout=8):
        self.d, self.base, self.timeout = driver, base_url.rstrip("/"), timeout

    def open(self, path):
        self.d.get(self.base + path)
        self.guard()
        return self

    def wait(self, cond, msg=""):
        return WebDriverWait(self.d, self.timeout).until(cond, msg)

    @property
    def path(self):
        return self.d.execute_script("return location.pathname").rstrip("/") or "/"

    def text(self):
        """Chu nguoi dung doc duoc tren trang (GN02)."""
        return self.d.find_element(By.TAG_NAME, "body").text

    def guard(self):
        """Loi moi truong thi BLOCKED (skip), khong tinh la FAIL cua ung dung."""
        t = self.text()
        if "Too Many Requests" in t or "Too many login attempts" in t:
            pytest.skip("BLOCKED: he thong gioi han so lan gui, chay lai sau 1 phut")

    def submit_and_wait(self, form, via_enter=None):
        """Gui form roi doi trang moi tai xong."""
        old = self.d.find_element(By.TAG_NAME, "html")
        if via_enter is not None:
            via_enter.send_keys("\n")
        else:
            btn = form.find_element(By.CSS_SELECTOR, "button[type=submit], input[type=submit], button:not([type])")
            # Cuon tuc thi: trang bat cuon muot nen bam ngay se truot nut
            self.d.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'instant'})", btn)
            btn.click()

        def replaced(_):
            # Trang cu da bi thay: tuy thoi diem, ChromeDriver bao stale hoac loi khac
            try:
                old.is_enabled()
                return False
            except (StaleElementReferenceException, WebDriverException):
                return True
        self.wait(replaced, "Form khong duoc gui, kiem tra rang buoc phia trinh duyet")
        self.wait(lambda d: d.execute_script("return document.readyState") == "complete")
        self.guard()

    def relax_client_validation(self, form):
        """Bo required/maxlength/pattern cua trinh duyet de may chu phai tu kiem tra."""
        self.d.execute_script("""
            const f = arguments[0]; f.noValidate = true;
            f.querySelectorAll('input,select,textarea').forEach(e => {
              for (const a of ['required','maxlength','minlength','pattern','min','max','step'])
                e.removeAttribute(a);
              if (e.type === 'email') e.type = 'text';
            });""", form)

    def set_value(self, el, value):
        """Dat gia tri nhanh va dung cho chuoi dai, tieng Viet."""
        self.d.execute_script("""
            const [e, v] = arguments; e.value = v;
            e.dispatchEvent(new Event('input', {bubbles: true}));
            e.dispatchEvent(new Event('change', {bubbles: true}));""", el, value)

    def add_hidden(self, form, name, value):
        self.d.execute_script("""
            const [f, n, v] = arguments; const i = document.createElement('input');
            i.type = 'hidden'; i.name = n; i.value = v; f.appendChild(i);""", form, name, value)

    def logout(self):
        """Dang xuat bang form POST /logout tren giao dien."""
        self.open("/dashboard")
        try:
            form = self.d.find_element(By.CSS_SELECTOR, "form[action*=logout]")
        except NoSuchElementException:
            pytest.skip("BLOCKED: khong tim thay form dang xuat, cap nhat BasePage.logout")
        old = self.d.find_element(By.TAG_NAME, "html")
        self.d.execute_script("arguments[0].submit()", form)

        def replaced(_):
            try:
                old.is_enabled()
                return False
            except WebDriverException:
                return True
        self.wait(replaced)
        self.wait(lambda d: d.execute_script("return document.readyState") == "complete")
