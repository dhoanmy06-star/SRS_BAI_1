import pytest

from pages.login_page import LoginPage
from pages.profile_page import ProfilePage


@pytest.fixture
def login3(driver, cfg, wait_s):
    return LoginPage(driver, cfg["bai3"]["base_url"], wait_s)


@pytest.fixture
def profile(driver, cfg, wait_s, sv_a, login3):
    """Dang nhap SV A, luu gia tri goc va tra lai sau moi test."""
    login3.login(sv_a["username"], sv_a["password"])
    assert login3.path == "/dashboard", "Khong dang nhap duoc SV A, kiem tra config.ini"
    page = ProfilePage(driver, cfg["bai3"]["base_url"], wait_s)
    page.original = page.values()
    yield page
    if not login3.has_session():
        login3.login(sv_a["username"], sv_a["password"])
    if page.values() != page.original:
        page.save(**page.original)
        assert page.values() == page.original, "Khong khoi phuc duoc du lieu goc, hay seed lai"
