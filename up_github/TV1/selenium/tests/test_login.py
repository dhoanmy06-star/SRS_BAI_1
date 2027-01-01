"""B2-01 (TV1) - SRS Bai 2: LG01-LG05, LG07, GN01-GN02."""
import pytest

from pages.login_page import LoginPage as L


@pytest.fixture
def page(driver, cfg, wait_s):
    return L(driver, cfg["bai2"]["base_url"], wait_s)


def assert_rejected(page, *messages):
    text = page.text()
    assert page.path == "/login", "Phai o lai trang Dang nhap"
    for m in messages:
        assert m in text, f"Thieu thong bao: {m}"
    for m in (*L.ALL_INPUT_MESSAGES, L.MSG_INVALID):
        if m not in messages:
            assert m not in text, f"Thua thong bao: {m}"
    assert not page.has_session(), "Khong duoc tao phien dang nhap"


@pytest.mark.parametrize("field,enter", [
    pytest.param("username", False, id="B2-01-TC01-username-nut"),
    pytest.param("username", True, id="B2-01-TC02-username-Enter"),
    pytest.param("email", False, id="B2-01-TC03-email-nut"),
])
def test_dang_nhap_hop_le(page, sv_a, field, enter):
    page.login(sv_a[field], sv_a["password"], enter=enter)
    assert page.path == "/dashboard"
    assert page.has_session()


@pytest.mark.parametrize("user,pw,messages", [
    pytest.param("", "Sai12345", [L.MSG_USER_REQUIRED], id="B2-01-TC04-thieu-username"),
    pytest.param("sv001", "", [L.MSG_PASS_REQUIRED], id="B2-01-TC05-thieu-password"),
    pytest.param("u" * 49, "Sai12345", [L.MSG_INVALID], id="B2-01-TC07-username-49"),
    pytest.param("u" * 50, "Sai12345", [L.MSG_INVALID], id="B2-01-TC08-username-50"),
    pytest.param("u" * 51, "Sai12345", [L.MSG_USER_MAX], id="B2-01-TC09-username-51"),
    pytest.param("sv001", "p" * 49, [L.MSG_INVALID], id="B2-01-TC10-password-49"),
    pytest.param("sv001", "p" * 50, [L.MSG_INVALID], id="B2-01-TC11-password-50"),
    pytest.param("sv001", "p" * 51, [L.MSG_PASS_MAX], id="B2-01-TC12-password-51"),
    pytest.param("e" * 39 + "@example.com", "Sai12345", [L.MSG_USER_MAX], id="B2-01-TC13-email-51"),
    pytest.param("khong_ton_tai_tv1", "Sai12345", [L.MSG_INVALID], id="B2-01-TC17-sai-ca-hai"),
    pytest.param("u", "Sai12345", [L.MSG_INVALID], id="B2-01-TC18-username-1"),
    pytest.param("uu", "Sai12345", [L.MSG_INVALID], id="B2-01-TC19-username-2"),
    # Dung sv003 de khong lam khoa tai khoan sv001, sv002 vi sai nhieu lan
    pytest.param("sv003", "p", [L.MSG_INVALID], id="B2-01-TC20-password-1"),
    pytest.param("sv003", "pp", [L.MSG_INVALID], id="B2-01-TC21-password-2"),
])
def test_du_lieu_nhap(page, user, pw, messages):
    page.login(user, pw)
    assert_rejected(page, *messages)


def test_thieu_ca_hai(page):
    """B2-01-TC06: SRS khong bat buoc hien dong thoi hai loi, can it nhat mot loi dung."""
    page.login("", "")
    text = page.text()
    assert page.path == "/login"
    assert L.MSG_USER_REQUIRED in text or L.MSG_PASS_REQUIRED in text
    assert L.MSG_INVALID not in text
    assert not page.has_session()


@pytest.mark.parametrize("case", [
    pytest.param("sai_tai_khoan", id="B2-01-TC14-tai-khoan-khong-ton-tai"),
    pytest.param("sai_mat_khau", id="B2-01-TC15-sai-mat-khau"),
])
def test_sai_thong_tin_xac_thuc(page, sv_a, case):
    """Hai nguyen nhan sai phai cho cung mot thong bao LG05."""
    if case == "sai_tai_khoan":
        page.login("khong_ton_tai_tv1", sv_a["password"])
    else:
        page.login(sv_a["username"], sv_a["password"] + "x")
    assert_rejected(page, L.MSG_INVALID)


def test_mat_khau_khong_bi_lo(page, sv_a):
    """B2-01-TC16: o password che ky tu; mat khau khong nam trong URL, trang hay loi."""
    page.open_login()
    assert page.password.get_attribute("type") == "password"
    secret = "BiMat_TV1_987"
    page.login(sv_a["username"], secret)
    assert secret not in page.d.current_url
    assert secret not in page.d.page_source
    assert page.password.get_attribute("type") == "password"
    assert page.password.get_property("value") == ""
