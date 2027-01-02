import configparser
import csv
import logging
import os
import pathlib

import pytest
from selenium import webdriver

from db import ACTOR, DB
from pages import LoginPage, SectionsPage

HERE = pathlib.Path(__file__).parent
SHOTS = HERE / "screenshots"
LOGS = HERE / "logs"
log = logging.getLogger("tv3")


def pytest_configure(config):
    SHOTS.mkdir(exist_ok=True)
    LOGS.mkdir(exist_ok=True)
    handler = logging.FileHandler(LOGS / "b3_tv3_chi_tiet.log", mode="w", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(message)s", "%Y-%m-%d %H:%M:%S"))
    log.addHandler(handler)
    log.setLevel(logging.INFO)
    config._tv3_rows = []


@pytest.fixture(scope="session")
def cfg():
    parser = configparser.ConfigParser(interpolation=None)
    parser.read(HERE / "config.ini", encoding="utf-8")
    return {k: os.environ.get(k.upper(), v) for k, v in parser["tv3"].items()}


@pytest.fixture
def db(cfg):
    database = DB(cfg)
    database.setup()
    yield database
    database.teardown()


@pytest.fixture
def driver(cfg):
    firefox = cfg["browser"].lower() == "firefox"
    opt = webdriver.FirefoxOptions() if firefox else webdriver.ChromeOptions()
    if cfg["headless"].lower() == "true":
        opt.add_argument("-headless" if firefox else "--headless=new")
    d = webdriver.Firefox(options=opt) if firefox else webdriver.Chrome(options=opt)
    d.set_window_size(1366, 900)
    yield d
    d.quit()


@pytest.fixture
def guest(driver, cfg, db):
    return SectionsPage(driver, cfg["base_url"], int(cfg["wait"]))


@pytest.fixture
def sections(driver, cfg, db):
    """Trang Tim lop hoc phan, da dang nhap bang sv006."""
    args = (driver, cfg["base_url"], int(cfg["wait"]))
    LoginPage(*args).login(ACTOR, cfg["password"])
    return SectionsPage(*args)


def shot(driver, name):
    path = str(SHOTS / f"{name}.png")
    if hasattr(driver, "save_full_page_screenshot"):  # Firefox: chup ca trang
        driver.save_full_page_screenshot(path)
    else:
        driver.save_screenshot(path)
    log.info("  anh: screenshots/%s.png", name)


@pytest.fixture
def tc(request, driver):
    """tc(ma) khai bao ma test case; tra ve ham ghi log va ham chup anh."""
    class TC:
        def __call__(self, ma):
            self.ma = ma
            request.node.tc_ma, request.node.tc_notes = ma, []
            log.info("=== %s | %s", ma, request.node.name)
            return self

        def note(self, text):
            request.node.tc_notes.append(text)
            log.info("  %s", text)

        def shot(self, suffix):
            shot(driver, f"{self.ma}_{suffix}")
    return TC()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    report = (yield).get_result()
    if report.when != "call" or not hasattr(item, "tc_ma"):
        return
    status = "PASS" if report.passed else "FAIL"
    reason = "" if report.passed else str(call.excinfo.value).split("\n")[0]
    driver = item.funcargs.get("driver")
    if driver:
        shot(driver, f"{item.tc_ma}_ketqua_{status}")
    log.info("  => %s %s", status, reason)
    item.config._tv3_rows.append([item.tc_ma, status, " | ".join(item.tc_notes), reason])


def pytest_sessionfinish(session):
    rows = sorted(session.config._tv3_rows)
    with open(LOGS / "ket_qua.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["TC ID", "Trang thai", "Ket qua thuc te", "Ly do FAIL"])
        w.writerows(rows)
    passed = sum(r[1] == "PASS" for r in rows)
    log.info("TONG: %d TC, %d PASS, %d FAIL", len(rows), passed, len(rows) - passed)
