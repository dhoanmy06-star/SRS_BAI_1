"""B3-05: Tim kiem lop hoc phan (CS01-CS03)."""

HEADERS = ["Lớp học phần", "Lịch học", "Tín chỉ", "Sĩ số", "Trạng thái"]


def test_cs01_danh_sach(sections, db, tc):
    t = tc("TC-CS-01")
    expected = db.visible_sections()
    sections.open("/sections")
    term = db.term["name"]
    t.shot("trang1")
    assert sections.headers()[:5] == HEADERS
    assert sections.d.find_element("tag name", "body").text.count(term) == 1
    assert sections.total() == len(expected)
    actual = sections.all_codes(len(expected))
    t.note(f"mong doi {len(expected)} lop, thuc te {len(actual)}: {actual}")
    assert sorted(actual) == expected  # khong thieu, khong thua, khong lap
    assert "TV3B-02" not in actual and "TV3-KY-CU" not in actual


def test_cs02_si_so_khong_tinh_dang_ky_huy(sections, tc):
    t = tc("TC-CS-02")
    sections.search("TV3A-01")
    info = sections.info("TV3A-01")
    t.note(f"1 active + 1 cancelled, hien thi {info['si_so']}/{info['suc_chua']}")
    assert info["si_so"] == 1


def _search(sections, db, tc_obj, keyword):
    sections.search(keyword)
    expected, actual = db.visible_sections(keyword), sorted(sections.codes())
    tc_obj.note(f"tu khoa '{keyword}': mong doi {expected}, thuc te {actual}")
    assert expected, "Fixture sai: khong co lop nao khop"
    assert actual == expected


def test_cs03_theo_ma_lop(sections, db, tc):
    _search(sections, db, tc("TC-CS-03"), "TV3A-02")


def test_cs04_theo_ma_mon(sections, db, tc):
    _search(sections, db, tc("TC-CS-04"), "TV3B")  # TV3B-02 la draft nen khong hien


def test_cs05_theo_ten_mon(sections, db, tc):
    _search(sections, db, tc("TC-CS-05"), "Chuyên đề Alpha")  # khong lay lop ky cu


def test_cs06_khong_khop(sections, tc):
    t = tc("TC-CS-06")
    sections.search("KHONG-TON-TAI-999")
    body = sections.d.find_element("tag name", "tbody").text.strip()
    t.note(f"so lop={len(sections.codes())}, thong bao='{body}'")
    assert sections.codes() == []
    assert sections.total() == 0
    assert "Không tìm thấy lớp phù hợp" in body  # CAN doi chieu SRS


def test_cs07_xoa_loc(sections, db, tc):
    t = tc("TC-CS-07")
    sections.search("TV3A-02")
    assert sections.total() == 1
    t.shot("truoc_khi_xoa_loc")
    sections.clear_filter()
    t.note(f"sau khi xoa loc: {sections.total()} lop")
    assert sections.d.find_element("name", "q").get_attribute("value") == ""
    assert sections.total() == len(db.visible_sections())


def test_cs08_con_mot_cho(sections, tc):
    t = tc("TC-CS-08")
    sections.search("TV3A-01")
    info = sections.info("TV3A-01")
    t.note(str(info))
    assert info == {"si_so": 1, "suc_chua": 2, "trang_thai": "Còn chỗ", "nut": "bam_duoc"}


def test_cs09_day(sections, tc):
    t = tc("TC-CS-09")
    sections.search("TV3A-02")
    info = sections.info("TV3A-02")
    t.note(str(info))
    assert info == {"si_so": 2, "suc_chua": 2, "trang_thai": "Đã đầy", "nut": "bi_khoa"}
