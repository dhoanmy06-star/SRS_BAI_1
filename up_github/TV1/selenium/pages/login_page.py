from selenium.webdriver.common.by import By

from pages.base import BasePage


class LoginPage(BasePage):
    MSG_USER_REQUIRED = "Vui lòng nhập thông tin username"
    MSG_PASS_REQUIRED = "Vui lòng nhập thông tin password"
    MSG_USER_MAX = "Username có nhiều nhất 50 ký tự"
    MSG_PASS_MAX = "Password có nhiều nhất 50 ký tự"
    MSG_INVALID = "Thông tin đăng nhập không hợp lệ."
    ALL_INPUT_MESSAGES = (MSG_USER_REQUIRED, MSG_PASS_REQUIRED, MSG_USER_MAX, MSG_PASS_MAX)

    def open_login(self):
        return self.open("/login")

    @property
    def password(self):
        return self.d.find_element(By.CSS_SELECTOR, "form input[type=password]")

    @property
    def form(self):
        return self.password.find_element(By.XPATH, "./ancestor::form")

    @property
    def username(self):
        return self.form.find_element(By.CSS_SELECTOR, "input[type=text], input[type=email], input:not([type])")

    @property
    def remember(self):
        return self.form.find_element(By.CSS_SELECTOR, "input[type=checkbox]")

    def login(self, user, pw, remember=False, enter=False, relax=True):
        self.open_login()
        if relax:
            self.relax_client_validation(self.form)
        self.username.send_keys(user)
        self.password.send_keys(pw)
        if remember and not self.remember.is_selected():
            self.d.execute_script("arguments[0].click()", self.remember)
        self.submit_and_wait(self.form, via_enter=self.password if enter else None)
        return self

    def has_session(self):
        """Co phien khi /dashboard mo duoc ma khong bi day ve /login."""
        self.open("/dashboard")
        return self.path == "/dashboard"
