import configparser
import pathlib
import re
import shutil
import tempfile

import pytest
from selenium import webdriver

HERE = pathlib.Path(__file__).parent
ANH = HERE / "ket_qua" / "anh_loi"


@pytest.fixture(scope="session")
def cfg():
    path = HERE / "config.ini"
    if not path.exists():
        pytest.exit("Chua co selenium/config.ini, hay chep tu config.example.ini va dien tai khoan test")
    c = configparser.ConfigParser(interpolation=None)
    c.read(path, encoding="utf-8")
    return c


def account(cfg, name, *need):
    acc = dict(cfg[name])
    missing = [k for k in ("username", "password", *need) if not acc.get(k)]
    if missing:
        pytest.skip(f"BLOCKED: config.ini [{name}] thieu {', '.join(missing)}")
    return acc


@pytest.fixture(autouse=True)
def _ghi_ma_tc(request, record_property):
    """Dua ma TC tu docstring vao file JUnit de tong_hop_ket_qua.py truy vet."""
    for tc in re.findall(r"B\d-\d\d-TC\d\d", request.function.__doc__ or ""):
        record_property("tc", tc)


@pytest.fixture
def sv_a(cfg):
    return account(cfg, "sv_a", "email", "ma_sinh_vien", "ho_ten")


@pytest.fixture
def sv_b(cfg):
    return account(cfg, "sv_b", "email", "ma_sinh_vien", "ho_ten")


@pytest.fixture
def wait_s(cfg):
    return cfg.getint("chung", "cho_toi_da_giay", fallback=8)


@pytest.fixture
def make_driver(cfg, request):
    """Mo trinh duyet; truyen profile_dir de thu dong/mo lai trinh duyet."""
    drivers = []

    def _make(profile_dir=None):
        o = webdriver.ChromeOptions()
        if cfg.getboolean("chung", "headless", fallback=False):
            o.add_argument("--headless=new")
        o.add_argument("--window-size=1366,900")
        o.add_argument("--disable-background-networking")
        for a in cfg.get("chung", "chrome_args", fallback="").split():
            o.add_argument(a)
        if profile_dir:
            o.add_argument(f"--user-data-dir={profile_dir}")
        # Tat hop thoai luu mat khau
        o.add_experimental_option("prefs", {"credentials_enable_service": False,
                                            "profile.password_manager_enabled": False})
        d = webdriver.Chrome(options=o)
        d.set_script_timeout(20)
        drivers.append(d)
        return d

    request.node._drivers = drivers
    yield _make
    for d in drivers:
        try:
            d.quit()
        except Exception:
            pass


@pytest.fixture
def driver(make_driver):
    return make_driver()


@pytest.fixture
def profile_dir():
    p = tempfile.mkdtemp(prefix="uniportal_")
    yield p
    shutil.rmtree(p, ignore_errors=True)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    rep = (yield).get_result()
    if rep.when == "call" and rep.failed:
        ANH.mkdir(parents=True, exist_ok=True)
        for i, d in enumerate(getattr(item, "_drivers", [])):
            try:
                ten = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in item.name)[:120]
                d.save_screenshot(str(ANH / f"{ten}_{i}.png"))
            except Exception:
                pass
