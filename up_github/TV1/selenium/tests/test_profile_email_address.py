"""B3-02 (TV1) - SRS Bai 3: PF04, PF08, PF09."""
import pytest

from profile_support import login3, profile  # noqa: F401


def email_len(n):
    """Email dung n ky tu (253-255), dung dinh dang: phan truoc @ dai 64,
    ba nhan ten mien dai 60-62 de chi co do dai tong la yeu to dang kiem tra."""
    rest = n - 64 - 1 - 4 - 2
    q, r = divmod(rest, 3)
    e = "a" * 64 + "@" + ".".join("d" * (q + (i < r)) for i in range(3)) + ".com"
    assert len(e) == n
    return e


def assert_not_saved(profile):
    assert not profile.success_shown(), "Khong duoc bao thanh cong"
    assert profile.values() == profile.original, "Khong duoc luu bat ky phan nao"


@pytest.mark.parametrize("email", [
    pytest.param("", id="B3-02-TC01-trong"),
    pytest.param("abc", id="B3-02-TC02-khong-co-a-cong"),
    pytest.param("abc@", id="B3-02-TC03-thieu-ten-mien"),
    pytest.param("@example.com", id="B3-02-TC04-thieu-phan-truoc"),
    pytest.param("a b@example.com", id="B3-02-TC05-co-khoang-trang"),
    pytest.param(email_len(255), id="B3-02-TC06-255-ky-tu"),
])
def test_email_sai_bi_tu_choi(profile, email):
    truoc = set(profile.open_profile().text().splitlines())
    profile.save(email=email)
    moi = [x for x in profile.text().splitlines() if x not in truoc]
    assert any("email" in x.lower() for x in moi), "Phai co thong bao loi ve email"
    assert_not_saved(profile)


@pytest.mark.parametrize("email", [
    pytest.param("tv1.hople@example.com", id="B3-02-TC07-thong-thuong"),
    pytest.param(email_len(253), id="B3-02-TC08-253-ky-tu"),
    pytest.param(email_len(254), id="B3-02-TC09-254-ky-tu"),
])
def test_email_hop_le_duoc_luu(profile, email):
    profile.save(email=email)
    assert profile.success_shown()
    assert profile.values()["email"] == email


@pytest.mark.parametrize("change", [
    pytest.param(str.lower, id="B3-02-TC10-trung-email-B"),
    pytest.param(str.upper, id="B3-02-TC11-trung-khac-hoa-thuong"),
])
def test_email_trung_sinh_vien_khac(profile, sv_b, change):
    profile.save(email=change(sv_b["email"]))
    assert_not_saved(profile)


def test_giu_nguyen_email_cua_minh(profile):
    """B3-02-TC12: luu lai chinh email cua minh khong bi tinh la trung."""
    profile.save(email=profile.original["email"], address="Địa chỉ TC12")
    assert profile.success_shown()
    assert profile.values()["address"] == "Địa chỉ TC12"


@pytest.mark.parametrize("address", [
    pytest.param("", id="B3-02-TC13-trong"),
    pytest.param("A", id="B3-02-TC20-1-ky-tu"),
    pytest.param("đ" * 254, id="B3-02-TC14-254"),
    pytest.param("đ" * 255, id="B3-02-TC15-255"),
])
def test_dia_chi_hop_le(profile, address):
    profile.save(address="Địa chỉ trước")
    profile.save(address=address)
    assert profile.success_shown()
    assert profile.values()["address"] == address


def test_dia_chi_256_bi_tu_choi(profile):
    """B3-02-TC16"""
    profile.save(address="đ" * 256)
    assert_not_saved(profile)


@pytest.mark.parametrize("changes", [
    pytest.param({"email": "sai-dinh-dang", "address": "Địa chỉ mới hợp lệ"},
                 id="B3-02-TC17-email-sai-dia-chi-dung"),
    pytest.param({"email": "tv1.atomic@example.com", "address": "đ" * 256},
                 id="B3-02-TC18-email-dung-dia-chi-sai"),
    pytest.param({"email": "sai-dinh-dang", "address": "đ" * 256},
                 id="B3-02-TC19-ca-hai-sai"),
])
def test_mot_truong_sai_khong_luu_phan_nao(profile, changes):
    profile.save(**changes)
    assert_not_saved(profile)
