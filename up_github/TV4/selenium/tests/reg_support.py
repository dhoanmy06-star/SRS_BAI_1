import uuid

import pytest

from pages.login_page import LoginPage
from pages.registration_page import RegistrationPage

LOP = "HP101"          # lop con cho, SV006 du dieu kien
LOP_2 = "HP301"        # chi dung cho ca dang ky lai
HOC_PHI = 3 * 450_000  # HP101 co 3 tin chi


@pytest.fixture
def as_user(make_driver, cfg, wait_s):
    def _login(username):
        d, url = make_driver(), cfg["bai3"]["base_url"]
        login = LoginPage(d, url, wait_s).login(username, cfg["chung"]["mat_khau_test"])
        assert login.path == "/dashboard", f"Khong dang nhap duoc {username}"
        page = RegistrationPage(d, url, wait_s)
        page.login_page, page.password = login, cfg["chung"]["mat_khau_test"]
        return page
    return _login


@pytest.fixture
def sv(as_user):
    """SV006 chua dang ky HP101 luc bat dau va sau khi ket thuc."""
    page = as_user("sv006")
    if page.active(LOP):
        page.cancel(LOP)
    yield page
    if not page.login_page.has_session():
        page.login_page.login("sv006", page.password)
    if page.active(LOP):
        page.cancel(LOP)


@pytest.fixture
def da_dang_ky(sv):
    sv.register(LOP, f"tv4-{uuid.uuid4().hex[:12]}")
    assert len(sv.active(LOP)) == 1, "Khong tao duoc dang ky de chuan bi"
    return sv
