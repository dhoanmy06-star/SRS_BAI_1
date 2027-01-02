"""B3-06: Tu choi dang ky (RG01, RG02, RG07)."""
from datetime import datetime, timedelta

import pytest


def assert_rejected(sections, db, t, code, before):
    after = db.snapshot(code)
    message = sections.alert("danger")
    t.note(f"truoc: {before}")
    t.note(f"sau:   {after}")
    t.note(f"thong bao loi: '{message}' | thong bao thanh cong: '{sections.alert('success')}'")
    assert after == before, f"Du lieu bi thay doi: truoc {before}, sau {after}"
    assert message, "Khong neu nguyen nhan tu choi"


def test_rg01_khach(guest, db, tc):
    t = tc("TC-RG-01")
    before = db.snapshot("TV3A-01")
    guest.open("/login")  # lay CSRF token cua khach
    # Tu tao form POST vi khach khong nhin thay nut Dang ky
    guest.d.execute_script("""
        const f = document.createElement('form'); f.method = 'post'; f.action = arguments[0];
        f.appendChild(document.querySelector('[name=_token]').cloneNode());
        const b = document.createElement('button'); b.id = 'tv3'; b.textContent = 'gui';
        f.appendChild(b); document.body.prepend(f);""",
        f"{guest.base}/sections/{db.sec['TV3A-01']}/register")
    guest.click_and_wait(guest.d.find_element("id", "tv3"))
    after = db.snapshot("TV3A-01")
    t.note(f"bi chuyen den {guest.path()}; truoc {before}; sau {after}")
    assert guest.path() == "/login"
    assert after == before


def unpublish(db):
    db.run("UPDATE course_sections SET status='draft' WHERE id=%s", db.sec["TV3A-01"])


def move_to_old_term(db):
    db.run("UPDATE course_sections SET term_id=%s WHERE id=%s", db.old_term, db.sec["TV3A-01"])


def close_window(db):
    db.run("UPDATE terms SET close_at=%s WHERE id=%s",
           datetime.now() - timedelta(days=1), db.term["id"])


@pytest.mark.parametrize("ma, change", [
    ("TC-RG-02", unpublish), ("TC-RG-03", move_to_old_term), ("TC-RG-04", close_window),
], ids=["chua_cong_bo", "ky_khac", "dong_dot"])
def test_rg02_04_doi_dieu_kien(sections, db, tc, ma, change):
    t = tc(ma)
    sections.search("TV3A-01")
    button = sections.button("TV3A-01")  # trang mo khi con hop le
    change(db)                           # dieu kien doi sau do
    before = db.snapshot("TV3A-01")
    sections.click_and_wait(button)
    assert_rejected(sections, db, t, "TV3A-01", before)


def test_rg05_con_mot_cho(sections, db, tc):
    """Doi chung: chung minh luong dang ky hop le van hoat dong."""
    t = tc("TC-RG-05")
    sections.search("TV3A-01")
    before = db.snapshot("TV3A-01")
    t.shot("truoc")
    sections.click_and_wait(sections.button("TV3A-01"))
    after = db.snapshot("TV3A-01")
    t.note(f"truoc: {before}")
    t.note(f"sau:   {after}")
    assert sections.alert("success")
    assert after["tong_dang_ky"] == before["tong_dang_ky"] + 1
    assert after["si_so"] == 2
    assert after["hoa_don"][0][0] == before["hoa_don"][0][0] + 3 * 450_000


def test_rg06_day_nut_bi_khoa(sections, db, tc):
    t = tc("TC-RG-06")
    sections.search("TV3A-02")
    before = db.snapshot("TV3A-02")
    button = sections.button("TV3A-02")
    assert not button.is_enabled(), "Nut phai bi khoa"
    sections.d.execute_script("arguments[0].click()", button)  # nut disabled: khong gui gi
    after = db.snapshot("TV3A-02")
    t.note(f"nut bi khoa; truoc {before}; sau {after}")
    assert after == before


@pytest.mark.parametrize("ma, code", [("TC-RG-07", "TV3B-01"), ("TC-RG-08", "TV3A-02")],
                         ids=["vuot_si_so", "bo_khoa_nut"])
def test_rg07_08_may_chu_phai_tu_choi(sections, db, tc, ma, code):
    t = tc(ma)
    sections.search(code)
    before = db.snapshot(code)
    t.shot("truoc")
    sections.click_and_wait(sections.unlock(code))
    assert_rejected(sections, db, t, code, before)


def test_rg09_nguoi_khac_lay_cho_cuoi(sections, db, tc):
    """TC bo sung: khong sua HTML, cho cuoi bi lay sau khi trang da mo."""
    t = tc("TC-RG-09")
    sections.search("TV3A-01")
    button = sections.button("TV3A-01")
    t.shot("truoc")
    db.register("sv004", "TV3A-01")
    before = db.snapshot("TV3A-01")
    sections.click_and_wait(button)
    assert_rejected(sections, db, t, "TV3A-01", before)
