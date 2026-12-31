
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

SELECTOR_SUBMIT = '[data-testid="submit-request"]'


# ==============================
# KHỞI TẠO TRÌNH DUYỆT
# ==============================

driver = webdriver.Chrome()
wait = WebDriverWait(driver, 15)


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
    # BƯỚC 3: ĐẾM SỐ YÊU CẦU BAN ĐẦU
    # ==============================

    rows_before = driver.find_elements(
        By.CSS_SELECTOR,
        '[data-testid="request-row"]'
    )

    count_before = len(rows_before)

    print("Số yêu cầu trước kiểm thử:", count_before)


    # ==============================
    # BƯỚC 4: NHẬP YÊU CẦU TRÙNG
    # ==============================

    certificate_type = Select(
        driver.find_element(
            By.NAME,
            "certificate_type"
        )
    )

    certificate_type.select_by_value("enrollment")

    purpose = Select(
        driver.find_element(
            By.NAME,
            "purpose"
        )
    )

    purpose.select_by_value("personal_file")

    quantity = driver.find_element(
        By.NAME,
        "quantity"
    )

    quantity.clear()
    quantity.send_keys("1")

    email = driver.find_element(
        By.NAME,
        "contact_email"
    )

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

    print("PASS: Đã nhập yêu cầu đăng ký trùng")


    # ==============================
    # BƯỚC 5: GỬI YÊU CẦU
    # ==============================

    submit_button = wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, SELECTOR_SUBMIT)
        )
    )

    # Cuộn nút vào giữa màn hình
    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});",
        submit_button
    )

    time.sleep(1)

    # Bấm Enter thay cho click chuột
    submit_button.send_keys(Keys.ENTER)


    # ==============================
    # BƯỚC 6: KIỂM TRA THÔNG BÁO LỖI
    # ==============================

    error_message = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[data-testid="error-message"]')
        )
    )

    error_code = error_message.get_attribute("data-code")

    if error_code == "CERT_REQUEST_DUPLICATE":
        print("PASS: Hệ thống phát hiện yêu cầu đăng ký trùng")
    else:
        raise AssertionError(
            f"Sai mã lỗi. Nhận được: {error_code}"
        )


    # ==============================
    # BƯỚC 7: KIỂM TRA SỐ LƯỢNG YÊU CẦU
    # ==============================

    time.sleep(1)

    rows_after = driver.find_elements(
        By.CSS_SELECTOR,
        '[data-testid="request-row"]'
    )

    count_after = len(rows_after)

    print("Số yêu cầu sau kiểm thử:", count_after)

    if count_after == count_before:
        print("PASS: Không tạo thêm yêu cầu trùng")
    else:
        raise AssertionError(
            "FAIL: Số lượng yêu cầu đã thay đổi"
        )


    # ==============================
    # KẾT QUẢ
    # ==============================

    print("PASS: B2-05-TC03 HOÀN THÀNH")

    time.sleep(3)


except Exception as e:
    print("FAIL:", e)

    # Lưu ảnh màn hình khi kiểm thử thất bại
    driver.save_screenshot(
        "selenium/logs/TC03_error.png"
    )

    raise


finally:
    driver.quit()
