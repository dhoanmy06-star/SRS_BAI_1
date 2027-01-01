"""B2-02 (TV1) - SRS Bai 2: LG06, CE01, GN03."""
import pytest

import locators
from pages.certificate_page import CertificatePage
from pages.login_page import LoginPage


@pytest.fixture
def url(cfg):
    return cfg["bai2"]["base_url"]


def drop_session_cookie(d):
    """Chi giu cookie ghi nho, mo phong phien thuong da het."""
    for c in d.get_cookies():
        if not c["name"].startswith(locators.REMEMBER_COOKIE_PREFIX):
            d.delete_cookie(c["name"])


def test_ghi_nho_con_phien_sau_khi_mo_lai(make_driver, profile_dir, url, wait_s, sv_a):
    """B2-02-TC01"""
    d1 = make_driver(profile_dir)
    p = LoginPage(d1, url, wait_s).login(sv_a["username"], sv_a["password"], remember=True)
    assert p.path == "/dashboard"
    d1.quit()

    d2 = make_driver(profile_dir)
    p = LoginPage(d2, url, wait_s)
    p.open_login()
    drop_session_cookie(d2)
    assert p.has_session(), "Cookie ghi nho phai khoi phuc phien"


def test_khong_ghi_nho_thi_khong_co_cookie_ghi_nho(driver, url, wait_s, sv_a):
    """B2-02-TC02"""
    p = LoginPage(driver, url, wait_s).login(sv_a["username"], sv_a["password"])
    assert p.path == "/dashboard"
    drop_session_cookie(driver)
    assert not p.has_session()


def test_dang_xuat_vo_hieu_ghi_nho(make_driver, profile_dir, url, wait_s, sv_a):
    """B2-02-TC03"""
    d1 = make_driver(profile_dir)
    p = LoginPage(d1, url, wait_s).login(sv_a["username"], sv_a["password"], remember=True)
    assert p.path == "/dashboard"
    p.logout()
    assert not p.has_session()
    d1.quit()
    assert not LoginPage(make_driver(profile_dir), url, wait_s).has_session()


def test_khach_khong_xem_duoc_trang_giay(driver, url, wait_s):
    """B2-02-TC04"""
    c = CertificatePage(driver, url, wait_s).open_page()
    assert c.path == "/login"


def test_khach_khong_gui_duoc_yeu_cau(driver, url, wait_s, sv_a):
    """B2-02-TC05"""
    login, c = LoginPage(driver, url, wait_s), CertificatePage(driver, url, wait_s)
    login.login(sv_a["username"], sv_a["password"])
    req = c.payload(sv_a["email"])
    before = c.open_page().history_ids()
    login.logout()
    login.open_login()
    res = c.post_raw(req["action"], req["data"])
    assert res["path"] == "/login" or res["status"] in (401, 403, 419), res["status"]
    assert "CERT_REQUEST_CREATED" not in res["body"]
    login.login(sv_a["username"], sv_a["password"])
    assert c.open_page().history_ids() == before


def test_doi_student_id_khong_doi_chu_so_huu(make_driver, url, wait_s, sv_a, sv_b):
    """B2-02-TC06"""
    if not sv_b.get("student_id"):
        pytest.skip("BLOCKED: config.ini [sv_b] thieu student_id")
    da, db = make_driver(), make_driver()
    LoginPage(da, url, wait_s).login(sv_a["username"], sv_a["password"])
    LoginPage(db, url, wait_s).login(sv_b["username"], sv_b["password"])
    ca, cb = CertificatePage(da, url, wait_s), CertificatePage(db, url, wait_s)
    a0, b0 = set(ca.open_page().history_ids()), set(cb.open_page().history_ids())
    ca.create(sv_a["email"], extra={"student_id": sv_b["student_id"]})
    a1, b1 = set(ca.open_page().history_ids()), set(cb.open_page().history_ids())
    assert b1 == b0, "Yeu cau khong duoc ghi cho sinh vien B"
    assert len(a1 - a0) == 1, "Yeu cau phai thuoc sinh vien A dang dang nhap"


def test_khong_lo_lich_su_cheo(driver, url, wait_s, sv_a, sv_b):
    """B2-02-TC07: A dang xuat, B dang nhap tren cung trinh duyet."""
    login, c = LoginPage(driver, url, wait_s), CertificatePage(driver, url, wait_s)
    login.login(sv_a["username"], sv_a["password"])
    ids_a = set(c.open_page().history_ids())
    if not ids_a:
        c.create(sv_a["email"])
        ids_a = set(c.open_page().history_ids())
    assert ids_a, "Can it nhat mot yeu cau cua A de so sanh"
    login.logout()
    login.login(sv_b["username"], sv_b["password"])
    c.open_page()
    assert c.path == "/certificates"
    assert not ids_a & set(c.history_ids())
    assert sv_a["ma_sinh_vien"] not in c.d.page_source


def test_dang_xuat_roi_khong_vao_lai_duoc(driver, url, wait_s, sv_a):
    """B2-02-TC08"""
    login, c = LoginPage(driver, url, wait_s), CertificatePage(driver, url, wait_s)
    login.login(sv_a["username"], sv_a["password"])
    assert c.open_page().path == "/certificates"
    login.logout()
    assert c.open_page().path == "/login"
