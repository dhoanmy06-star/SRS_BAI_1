
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC


# ==============================
# CẤU HÌNH
# ==============================

BASE_URL = "http://127.0.0.1:8000"
USERNAME = "sv001"
PASSWORD = "Lab@12345"

SELECTOR_ROW = '[data-testid="request-row"]'
SELECTOR_SUBMIT = '[data-testid="submit-request"]'


# ==============================
# KHỞI TẠO TRÌNH DUYỆT
# ==============================

driver = webdriver.Chrome()
wait = WebDriverWait(driver, 20)


try:
    # ==============================
    # BƯỚC 1: ĐĂNG NHẬP
    # ==============================

    driver.get(BASE_URL + "/login")

    username_input = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[data-testid="login-username"]')
        )
    )

    password_input = driver.find_element(
        By.CSS_SELECTOR,
        '[data-testid="login-password"]'
    )

    username_input.send_keys(USERNAME)
    password_input.send_keys(PASSWORD)

    driver.find_element(
        By.CSS_SELECTOR,
        '[data-testid="login-submit"]'
    ).click()

    wait.until(EC.url_contains("/dashboard"))

    print("PASS: Đăng nhập thành công")


    # ==============================
    # BƯỚC 2: MỞ TRANG ĐĂNG KÝ
    # ==============================

    driver.get(BASE_URL + "/certificates")

    wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[data-testid="certificate-request-form"]')
        )
    )

    print("PASS: Mở trang đăng ký giấy xác nhận")


    # ==============================
    # BƯỚC 3: ĐẾM YÊU CẦU BAN ĐẦU
    # ==============================

    rows_before = driver.find_elements(
        By.CSS_SELECTOR,
        SELECTOR_ROW
    )

    count_before = len(rows_before)

    # Lưu lại ID các yêu cầu trước kiểm thử
    old_ids = {
        row.get_attribute("data-request-id")
        for row in rows_before
    }

    print("Số yêu cầu trước kiểm thử:", count_before)


    # ==============================
    # BƯỚC 4: NHẬP THÔNG TIN
    # ==============================

    Select(
        driver.find_element(By.NAME, "certificate_type")
    ).select_by_value("transcript")

    Select(
        driver.find_element(By.NAME, "purpose")
    ).select_by_value("personal_file")

    quantity = driver.find_element(By.NAME, "quantity")
    quantity.clear()
    quantity.send_keys("1")

    email = driver.find_element(By.NAME, "contact_email")
    email.clear()
    email.send_keys("sv001@stl.test")

    delivery_email = driver.find_element(
        By.CSS_SELECTOR,
        'input[name="delivery_method"][value="email"]'
    )

    driver.execute_script(
        "arguments[0].click();",
        delivery_email
    )

    confirm_checkbox = driver.find_element(
        By.NAME,
        "confirm_information"
    )

    if not confirm_checkbox.is_selected():
        driver.execute_script(
            "arguments[0].click();",
            confirm_checkbox
        )

    print("PASS: Đã nhập thông tin đăng ký loại giấy khác")


    # ==============================
    # BƯỚC 5: GỬI YÊU CẦU
    # ==============================

    submit_button = wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, SELECTOR_SUBMIT)
        )
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});",
        submit_button
    )

    time.sleep(0.5)

    # Gửi form bằng Enter, tránh click bị che
    submit_button.send_keys(Keys.ENTER)

    print("Đã gửi yêu cầu đăng ký")


    # ==============================
    # BƯỚC 6: KIỂM TRA THÔNG BÁO
    # ==============================

    wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[data-testid="success-message"]')
        )
    )

    print("PASS: Hệ thống hiển thị thông báo thành công")


    # ==============================
    # BƯỚC 7: KIỂM TRA YÊU CẦU MỚI
    # ==============================

    wait.until(
        lambda d: len(
            d.find_elements(By.CSS_SELECTOR, SELECTOR_ROW)
        ) == count_before + 1
    )

    rows_after = driver.find_elements(
        By.CSS_SELECTOR,
        SELECTOR_ROW
    )

    count_after = len(rows_after)

    if count_after == count_before + 1:
        print("PASS: Tạo đúng 1 yêu cầu mới")
    else:
        raise AssertionError(
            f"Số yêu cầu không đúng: trước {count_before}, sau {count_after}"
        )

    # Tìm dòng có ID chưa xuất hiện trước kiểm thử
    new_rows = [
        row for row in rows_after
        if row.get_attribute("data-request-id") not in old_ids
    ]

    if len(new_rows) != 1:
        raise AssertionError(
            f"Không xác định được đúng 1 yêu cầu mới. Tìm thấy: {len(new_rows)}"
        )

    new_row = new_rows[0]


    # ==============================
    # BƯỚC 8: KIỂM TRA LOẠI GIẤY
    # ==============================

    new_type = new_row.find_element(
        By.CSS_SELECTOR,
        '[data-testid="request-certificate-type"]'
    ).text.strip().lower()

    if "kết quả học tập" in new_type:
        print("PASS: Loại giấy xác nhận là transcript")
    else:
        raise AssertionError(
            f"Sai loại giấy xác nhận: {new_type}"
        )


    # ==============================
    # BƯỚC 9: KIỂM TRA TRẠNG THÁI
    # ==============================

    new_status = new_row.get_attribute("data-status")

    if new_status == "pending":
        print("PASS: Trạng thái yêu cầu là pending")
    else:
        raise AssertionError(
            f"Sai trạng thái yêu cầu: {new_status}"
        )


    # ==============================
    # KẾT QUẢ
    # ==============================

    print("PASS: B2-05-TC04 HOÀN THÀNH")

    time.sleep(2)


except Exception as e:
    print("FAIL:", e)

    driver.save_screenshot(
        "selenium/logs/TC04_error.png"
    )

    raise


finally:
    driver.quit()
