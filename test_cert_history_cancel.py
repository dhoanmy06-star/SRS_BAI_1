"""B2-06 (TV4) - SRS Bai 2: CE05-CE07, GN03."""
import re

import pytest

from pages.certificate_page import CertificatePage
from pages.history_page import HistoryPage
from pages.http import send
from pages.login_page import LoginPage


@pytest.fixture
def as_user(make_driver, cfg, wait_s):
    """Mo mot trinh duyet rieng va dang nhap bang tai khoan test."""
    def _login(username):
        d, url = make_driver(), cfg["bai2"]["base_url"]
        p = LoginPage(d, url, wait_s).login(username, cfg["chung"]["mat_khau_test"])
        assert p.path == "/dashboard", f"Khong dang nhap duoc {username}"
        page = HistoryPage(d, url, wait_s)
        page.form_page = CertificatePage(d, url, wait_s)
        return page
    return _login


def pending(page, email="sv006@stl.test"):
    """Lay mot yeu cau pending, chua co thi tao moi."""
    found = [r for r in page.rows() if r["status"] == "pending"]
    if not found:
        page.form_page.create(email)
        found = [r for r in page.rows() if r["status"] == "pending"]
    assert found
    return found[0]


def find(page, request_id):
    return next(r for r in page.rows() if r["id"] == request_id)


def cancel_raw(page, request_id):
    page.open_page()
    return send(page.d, f"{page.base}/certificates/{request_id}", method="DELETE")


def test_lich_su_du_8_truong(as_user):
    """B2-06-TC01"""
    page = as_user("sv006")
    row = pending(page)
    code, loai, muc_dich, so_ban, email, nhan, ngay, trang_thai = row["cells"]
    assert code
    assert loai.startswith("Giấy xác nhận")
    assert muc_dich == "Vay vốn học tập"
    assert so_ban == "1"
    assert email == "sv006@stl.test"
    assert "trực tiếp" in nhan
    assert re.fullmatch(r"\d{2}/\d{2}/\d{4} \d{2}:\d{2}", ngay)
    assert trang_thai == "Chờ xử lý"


def test_thu_tu_moi_nhat_truoc(as_user):
    """B2-06-TC02: created_at giam dan, trung created_at thi id giam dan."""
    codes = [r["code"] for r in as_user("sv005").rows() if r["code"].startswith("TV4-")]
    if len(codes) != 3:
        pytest.skip("BLOCKED: chua chay Tv4Bai2Seeder")
    assert codes == ["TV4-MOI", "TV4-CU-2", "TV4-CU-1"]


@pytest.mark.parametrize("user,code,label", [
    pytest.param("sv002", "CERT-TEST-002", "Chờ xử lý", id="B2-06-TC03-pending"),
    pytest.param("sv001", "CERT-TEST-001", "Đã hoàn thành", id="B2-06-TC04-completed"),
    pytest.param("sv003", "CERT-TEST-003", "Bị từ chối", id="B2-06-TC05-rejected"),
    pytest.param("sv004", "CERT-TEST-004", "Đã hủy", id="B2-06-TC06-cancelled"),
])
def test_nhan_trang_thai(as_user, user, code, label):
    row = next((r for r in as_user(user).rows() if r["code"] == code), None)
    if row is None:
        pytest.skip("BLOCKED: chua chay CertificateRequestTestSeeder")
    assert row["label"] == label


def test_lich_su_rieng_tung_sinh_vien(as_user):
    """B2-06-TC07"""
    a, b = as_user("sv001").rows(), as_user("sv002").rows()
    assert a and b
    assert not {r["code"] for r in a} & {r["code"] for r in b}


def test_chon_khong_thi_khong_doi(as_user):
    """B2-06-TC08"""
    page = as_user("sv006")
    row = pending(page)
    before = page.rows()
    modal = page.open_cancel_dialog(row["id"])
    modal.find_element("css selector", "[data-testid=dismiss-cancel-button]").click()
    page.wait(lambda _: not modal.is_displayed())
    assert page.rows() == before


def test_dong_y_huy_giu_dong_lich_su(as_user):
    """B2-06-TC09"""
    page = as_user("sv006")
    row, n = pending(page), len(page.rows())
    page.cancel(row["id"])
    assert page.result_code() == "CERT_REQUEST_CANCELLED"
    after = find(page, row["id"])
    assert (after["status"], after["label"]) == ("cancelled", "Đã hủy")
    assert len(page.rows()) == n


def test_dang_ky_lai_cung_loai_sau_khi_huy(as_user):
    """B2-06-TC10"""
    page = as_user("sv006")
    row = pending(page)
    page.cancel(row["id"])
    value = {"đang học": "enrollment", "kết quả": "transcript", "học phí": "tuition"}
    cert_type = next(v for k, v in value.items() if k in row["type"])
    page.open_page()
    page.form_page.fill_valid(cert_type, "sv006@stl.test")
    page.submit_and_wait(page.form_page.form)
    assert page.result_code() == "CERT_REQUEST_CREATED"
    same = [r for r in page.rows() if r["type"] == row["type"]]
    assert same[0]["status"] == "pending" and same[0]["id"] != row["id"]
    assert find(page, row["id"])["status"] == "cancelled"


def test_huy_lai_yeu_cau_da_huy(as_user):
    """B2-06-TC11"""
    page = as_user("sv006")
    row = pending(page)
    page.cancel(row["id"])
    before = page.rows()
    assert "CERT_CANCEL_NOT_ALLOWED" in cancel_raw(page, row["id"])["body"]
    assert page.rows() == before


@pytest.mark.parametrize("user,code", [
    pytest.param("sv001", "CERT-TEST-001", id="B2-06-TC12-huy-completed"),
    pytest.param("sv003", "CERT-TEST-003", id="B2-06-TC13-huy-rejected"),
])
def test_khong_huy_duoc_khi_khong_con_pending(as_user, user, code):
    page = as_user(user)
    before = page.rows()
    row = next(r for r in before if r["code"] == code)
    assert "CERT_CANCEL_NOT_ALLOWED" in cancel_raw(page, row["id"])["body"]
    assert page.rows() == before


def test_huy_yeu_cau_cua_nguoi_khac_tra_404(as_user):
    """B2-06-TC14"""
    owner, other = as_user("sv002"), as_user("sv001")
    before = owner.rows()
    row = next(r for r in before if r["status"] == "pending")
    assert cancel_raw(other, row["id"])["status"] == 404
    assert owner.rows() == before


def test_huy_yeu_cau_da_xong_cua_nguoi_khac_tra_404(as_user):
    """B2-06-TC15: khong phai chu so huu va khong con pending, van la 404."""
    owner, other = as_user("sv001"), as_user("sv002")
    before = owner.rows()
    row = next(r for r in before if r["status"] == "completed")
    assert cancel_raw(other, row["id"])["status"] == 404
    assert owner.rows() == before
