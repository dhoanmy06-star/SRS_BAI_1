"""B3-08 (TV4) - SRS Bai 3: RG06-RG07."""
from pages.http import send
from reg_support import HOC_PHI, LOP, LOP_2, as_user, da_dang_ky, sv  # noqa: F401


def test_huy_thanh_cong(da_dang_ky):  # noqa: F811
    """B3-08-TC01: het hieu luc, si so -1, hoa don giam dung hoc phi."""
    p = da_dang_ky
    a = p.snapshot(LOP)
    p.cancel(LOP)
    assert p.alert_text("success"), "Phai co thong bao thanh cong"
    b = p.snapshot(LOP)
    assert b["active"] == 0
    assert b["count"] == a["count"] - 1
    assert b["base"] == a["base"] - HOC_PHI
    assert b["total"] == a["total"] - HOC_PHI


def test_ket_qua_huy_con_sau_khi_tai_lai(da_dang_ky, as_user):  # noqa: F811
    """B3-08-TC02"""
    p = da_dang_ky
    p.cancel(LOP)
    a = p.snapshot(LOP)
    p.d.refresh()
    assert p.snapshot(LOP) == a
    assert as_user("sv006").snapshot(LOP) == a


def test_khong_xac_nhan_thi_khong_huy(da_dang_ky):  # noqa: F811
    """B3-08-TC03: bam Cancel trong hop thoai cua trinh duyet."""
    p = da_dang_ky
    a = p.snapshot(LOP)
    p.cancel(LOP, accept=False)
    assert p.snapshot(LOP) == a


def test_huy_lan_hai_bi_tu_choi(da_dang_ky):  # noqa: F811
    """B3-08-TC04"""
    p = da_dang_ky
    url = p.active(LOP)[0]["url"]
    p.cancel(LOP)
    a = p.snapshot(LOP)
    res = send(p.d, url, method="DELETE")
    assert p.snapshot(LOP) == a
    assert "alert-danger" in res["body"], "Phai neu nguyen nhan tu choi"


def test_khach_khong_huy_duoc(da_dang_ky):  # noqa: F811
    """B3-08-TC05"""
    p = da_dang_ky
    a = p.snapshot(LOP)
    url = p.active(LOP)[0]["url"]
    p.login_page.logout()
    p.open("/login")
    res = send(p.d, url, method="DELETE")
    assert res["path"] == "/login" or res["status"] in (401, 403, 419)
    p.login_page.login("sv006", p.password)
    assert p.snapshot(LOP) == a


def test_khong_huy_duoc_dang_ky_cua_nguoi_khac(da_dang_ky, as_user):  # noqa: F811
    """B3-08-TC06"""
    p = da_dang_ky
    a = p.snapshot(LOP)
    other = as_user("sv001")
    other.open("/registrations")
    send(other.d, p.active(LOP)[0]["url"], method="DELETE")
    assert p.snapshot(LOP) == a


def test_dang_ky_lai_sau_khi_huy(sv):  # noqa: F811
    """B3-08-TC07: dang ky, huy, dang ky lai hoan toan tren giao dien.
    Dang ky da huy khong con hieu luc (RG06) nen lan dang ky lai phai thanh cong (RG03, RG04)."""
    sv.register(LOP_2)
    a = sv.snapshot(LOP_2)
    assert a["active"] == 1, "Lan dang ky dau khong thanh cong, hay migrate:fresh --seed lai"
    sv.cancel(LOP_2)
    sv.register(LOP_2)
    assert sv.snapshot(LOP_2) == a, "Dang ky lai phai tao mot dang ky co hieu luc"


def test_nguoi_khac_huy_dang_ky_da_huy(da_dang_ky, as_user):  # noqa: F811
    """B3-08-TC08: khong phai chu so huu va dang ky khong con hieu luc."""
    p = da_dang_ky
    url = p.active(LOP)[0]["url"]
    p.cancel(LOP)
    a = p.snapshot(LOP)
    other = as_user("sv001")
    other.open("/registrations")
    send(other.d, url, method="DELETE")
    assert p.snapshot(LOP) == a
