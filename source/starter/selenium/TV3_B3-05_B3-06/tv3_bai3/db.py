"""Du lieu kiem thu: tu tao truoc moi test, tu xoa sau moi test."""
from datetime import datetime, timedelta

import pymysql

PREFIX = "TV3"
ACTOR = "sv006"  # sinh vien thuc hien dang ky


class DB:
    def __init__(self, cfg):
        name = cfg["db_name"]
        # Chan chay nham vao database chinh
        assert "bai3" in name or "test" in name, f"Khong cho phep ghi vao database '{name}'"
        self.con = pymysql.connect(
            host=cfg["db_host"], port=int(cfg["db_port"]), user=cfg["db_user"],
            password=cfg["db_password"], database=name, autocommit=True,
            charset="utf8mb4", cursorclass=pymysql.cursors.DictCursor)

    def q(self, sql, *args):
        with self.con.cursor() as c:
            c.execute(sql, args)
            return c.fetchall()

    def run(self, sql, *args):
        with self.con.cursor() as c:
            c.execute(sql, args)
            return c.lastrowid

    def student_id(self, code):
        return self.q("SELECT id FROM students WHERE LOWER(student_code)=%s", code)[0]["id"]

    # ---------- fixture ----------
    def cleanup(self):
        like = PREFIX + "%"
        # xoa lop se xoa luon dang ky cua lop (cascade)
        self.run("DELETE FROM course_sections WHERE section_code LIKE %s", like)
        self.run("DELETE FROM courses WHERE code LIKE %s", like)
        self.run("DELETE FROM terms WHERE code LIKE %s", like)

    def setup(self):
        self.cleanup()
        self.term = self.q("SELECT * FROM terms WHERE is_active=1 ORDER BY id DESC LIMIT 1")[0]
        # Mo dot dang ky du da qua ngay 01/02/2027
        now = datetime.now()
        self.run("UPDATE terms SET open_at=%s, close_at=%s WHERE id=%s",
                 now - timedelta(days=30), now + timedelta(days=30), self.term["id"])
        sid = self.student_id(ACTOR)
        self.invoice_backup = self.q("SELECT * FROM invoices WHERE student_id=%s", sid)

        old_term = self.run(
            "INSERT INTO terms(code,name,open_at,close_at,cancel_deadline,is_active) "
            "VALUES('TV3-OLD','TV3 Hoc ky cu','2026-01-01','2026-02-01','2026-01-15',0)")
        ca = self.run("INSERT INTO courses(code,name,credits) VALUES('TV3A','TV3 Chuyên đề Alpha',3)")
        cb = self.run("INSERT INTO courses(code,name,credits) VALUES('TV3B','TV3 Chuyên đề Beta',3)")

        self.sec = {}
        rows = [  # ma, mon, ky, suc chua, thu, trang thai, sinh vien dang ky
            ("TV3A-01", ca, self.term["id"], 2, 2, "published", ["sv001"]),
            ("TV3A-02", ca, self.term["id"], 2, 3, "published", ["sv001", "sv002"]),
            ("TV3B-01", cb, self.term["id"], 2, 6, "published", ["sv001", "sv002", "sv003"]),
            ("TV3B-02", cb, self.term["id"], 2, 6, "draft", []),
            ("TV3-KY-CU", ca, old_term, 2, 2, "published", []),
        ]
        for code, course, term, cap, day, status, students in rows:
            self.sec[code] = self.run(
                "INSERT INTO course_sections(section_code,course_id,term_id,capacity,weekday,"
                "start_time,end_time,room,status) VALUES(%s,%s,%s,%s,%s,'15:00','17:00','TV3-ROOM',%s)",
                code, course, term, cap, day, status)
            for s in students:
                self.register(s, code)
        # Mot dang ky DA HUY: khong duoc tinh vao si so
        self.register("sv002", "TV3A-01", status="cancelled")
        self.old_term = old_term

    def register(self, student, code, status="active"):
        self.run("INSERT INTO registrations(student_id,section_id,status) VALUES(%s,%s,%s)",
                 self.student_id(student), self.sec[code], status)

    def teardown(self):
        self.cleanup()
        t = self.term
        self.run("UPDATE terms SET open_at=%s, close_at=%s WHERE id=%s",
                 t["open_at"], t["close_at"], t["id"])
        for i in self.invoice_backup:  # tra hoa don cua sv006 ve nhu cu
            self.run("UPDATE invoices SET base_amount=%s, credit_balance=%s, total_amount=%s, status=%s "
                     "WHERE id=%s", i["base_amount"], i["credit_balance"], i["total_amount"],
                     i["status"], i["id"])

    # ---------- truy van doi chieu ----------
    def visible_sections(self, keyword=""):
        """Ket qua mong doi: lop published, thuoc ky active, khop tu khoa."""
        rows = self.q(
            "SELECT s.section_code, c.code, c.name FROM course_sections s "
            "JOIN courses c ON c.id=s.course_id WHERE s.status='published' AND s.term_id=%s",
            self.term["id"])
        k = keyword.lower()
        return sorted(r["section_code"] for r in rows
                      if any(k in str(v).lower() for v in r.values()))

    def snapshot(self, code):
        """So dang ky, si so cua lop, hoa don cua nguoi thuc hien."""
        sid = self.student_id(ACTOR)
        return {
            "tong_dang_ky": self.q("SELECT COUNT(*) n FROM registrations")[0]["n"],
            "si_so": self.q("SELECT COUNT(*) n FROM registrations WHERE section_id=%s AND status='active'",
                            self.sec[code])[0]["n"],
            "hoa_don": [(int(r["base_amount"]), int(r["total_amount"]), r["status"]) for r in
                        self.q("SELECT * FROM invoices WHERE student_id=%s ORDER BY id", sid)],
        }
