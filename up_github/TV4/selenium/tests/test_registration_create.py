"""B3-07 (TV4) - SRS Bai 3: RG03-RG05, RG07."""
import uuid

import pytest

from pages.http import send
from reg_support import HOC_PHI, LOP, as_user, da_dang_ky, sv  # noqa: F401


def test_dang_ky_thanh_cong(sv):  # noqa: F811
    """B3-07-TC01: dung mot dang ky, si so +1, hoa don tang dung hoc phi."""
    a = sv.snapshot(LOP)
    sv.register(LOP)
    assert sv.alert_text("success"), "Phai co thong bao thanh cong"
    b = sv.snapshot(LOP)
    assert b["active"] == a["active"] + 1 == 1
    assert b["count"] == a["count"] + 1
    assert b["base"] == a["base"] + HOC_PHI
    assert b["total"] == a["total"] + HOC_PHI


def test_con_sau_khi_tai_lai_va_dang_nhap_lai(da_dang_ky, as_user):  # noqa: F811
    """B3-07-TC02"""
    a = da_dang_ky.snapshot(LOP)
    da_dang_ky.d.refresh()
    assert da_dang_ky.snapshot(LOP) == a
    assert as_user("sv006").snapshot(LOP) == a


def test_giao_dien_khong_con_nut_dang_ky(da_dang_ky):  # noqa: F811
    """B3-07-TC03"""
    s = da_dang_ky.section(LOP)
    assert s["form"] is None
    assert "Đã đăng ký" in s["row"].text


@pytest.mark.parametrize("same_id", [
    pytest.param(True, id="B3-07-TC04-gui-lai-y-nguyen"),
    pytest.param(False, id="B3-07-TC05-gui-lai-request_id-moi"),
])
def test_gui_lap_bi_tu_choi(sv, same_id):  # noqa: F811
    url = sv.section(LOP)["form"].get_attribute("action")
    rid = f"tv4-{uuid.uuid4().hex[:12]}"
    sv.register(LOP, rid)
    a = sv.snapshot(LOP)
    assert a["active"] == 1
    sv.open("/sections")
    res = send(sv.d, url, {"request_id": rid if same_id else rid + "-lan2"})
    assert sv.snapshot(LOP) == a, "Khong duoc tang dang ky, si so, hoa don"
    assert "alert-danger" in res["body"], "Yeu cau lap phai bi tu choi va neu nguyen nhan"


def test_chi_hien_hoc_ky_dang_hoat_dong(sv):  # noqa: F811
    """B3-07-TC06: SV006 co dang ky ky cu (Tv4Bai3Seeder) nhung khong duoc hien."""
    sv.open("/registrations")
    text = sv.text()
    assert "TV4-CU-01" not in text and "Học kỳ cũ TV4" not in text
    assert "HP102" in text, "Dang ky cua ky hien tai phai hien"


def test_ten_hoc_ky_hien_mot_lan(sv):  # noqa: F811
    """B3-07-TC07"""
    sv.open("/registrations")
    ten = "Học kỳ 1 năm học 2026–2027"
    assert ten in sv.d.find_element("tag name", "h1").text
    assert sv.text().count(ten) == 1
