"""B3-01 (TV1) - SRS Bai 3: PF01-PF03."""
import pytest

import locators
from profile_support import login3, profile  # noqa: F401


def test_chi_hien_ho_so_cua_minh(profile, sv_a, sv_b):
    """B3-01-TC01"""
    s = profile.open_profile().shown()
    assert sv_a["ma_sinh_vien"] in s and sv_a["ho_ten"] in s
    assert sv_b["ma_sinh_vien"] not in s and sv_b["ho_ten"] not in s


def test_hien_du_truong_bat_buoc(profile, sv_a):
    """B3-01-TC02"""
    keys = ("ma_sinh_vien", "ho_ten", "ngay_sinh", "khoa", "khoa_hoc", "so_du")
    missing_cfg = [k for k in keys if not sv_a.get(k)]
    if missing_cfg:
        pytest.skip(f"BLOCKED: config.ini [sv_a] thieu {', '.join(missing_cfg)}")
    s = profile.open_profile().shown()
    assert [k for k in keys if sv_a[k] not in s] == []
    for k in profile.FIELDS:
        profile.get(k)  # bao loi neu thieu o thong tin lien he


@pytest.mark.parametrize("make_path", [
    pytest.param(lambda b: f"?student_id={b['student_id']}", id="B3-01-TC03-student_id-tren-URL"),
    pytest.param(lambda b: f"?student_code={b['ma_sinh_vien']}", id="B3-01-TC04-ma-SV-tren-URL"),
    pytest.param(lambda b: f"/{b['student_id']}", id="B3-01-TC05-id-trong-duong-dan"),
])
def test_doi_dinh_danh_tren_url(profile, sv_b, make_path):
    if not sv_b.get("student_id"):
        pytest.skip("BLOCKED: config.ini [sv_b] thieu student_id")
    profile.open_profile(make_path(sv_b))
    s = profile.shown()
    assert sv_b["ho_ten"] not in s
    assert sv_b["email"] not in s


def test_gui_them_truong_chi_doc(profile, sv_a):
    """B3-01-TC06: them truong chi doc vao yeu cau, du lieu goc khong doi."""
    s0 = profile.open_profile().shown()
    profile.save(extra=locators.READONLY_TAMPER)
    s1 = profile.open_profile().shown()
    assert s1 == s0
    assert sv_a["ma_sinh_vien"] in s1 and sv_a["ho_ten"] in s1


def test_cap_nhat_hop_le_ton_tai_sau_tai_lai(profile):
    """B3-01-TC07"""
    new = {
        "email": "tv1.capnhat@example.com", "phone": "0901234567",
        "address": "12 Nguyễn Huệ, Quận 1", "preferred": "phone",
        "emergency_name": "Nguyễn Văn Kiểm Thử", "emergency_phone": "0912345678",
    }
    profile.save(**new)
    assert profile.success_shown()
    assert profile.values() == new


def test_email_ho_so_va_tai_khoan_nhat_quan(profile, login3, sv_a):  # noqa: F811
    """B3-01-TC08: dang nhap duoc bang email moi, khong duoc bang email cu."""
    old, new = profile.original["email"], "tv1.dangnhap@example.com"
    profile.save(email=new)
    assert profile.values()["email"] == new
    login3.logout()
    login3.login(old, sv_a["password"])
    assert not login3.has_session(), "Email cu khong con la email tai khoan"
    login3.login(new, sv_a["password"])
    assert login3.has_session(), "Phai dang nhap duoc bang email moi"
