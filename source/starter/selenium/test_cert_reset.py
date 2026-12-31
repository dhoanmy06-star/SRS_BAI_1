
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from pathlib import Path


# =====================================
# 1. CẤU HÌNH
# =====================================

BASE_URL = "http://127.0.0.1:8000"
USERNAME = "sv001"
PASSWORD = "Lab@12345"
EMAIL = "sv001@stl.test"

LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)


# =====================================
# 2. KHỞI TẠO TRÌNH DUYỆT
# =====================================

driver = webdriver.Chrome()
wait = WebDriverWait(driver, 15)

try:

    # =================================
    # BƯỚC 1: ĐĂNG NHẬP
    # =================================

    driver.get(f"{BASE_URL}/login")

    username = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[data-testid="login-username"]')
        )
    )

    username.clear()
    username.send_keys(USERNAME)

    password = driver.find_element(
        By.CSS_SELECTOR, '[data-testid="login-password"]'
    )

    password.clear()
    password.send_keys(PASSWORD)

    driver.find_element(
        By.CSS_SELECTOR, '[data-testid="login-submit"]'
    ).click()

    wait.until(EC.url_contains("/dashboard"))

    print("PASS: Đăng nhập thành công")


    # =================================
    # BƯỚC 2: MỞ TRANG ĐĂNG KÝ
    # =================================

    driver.get(f"{BASE_URL}/certificates")

    wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[data-testid="certificate-request-form"]')
        )
    )

    print("PASS: Mở trang đăng ký giấy xác nhận")


    # =================================
    # BƯỚC 3: LƯU LỊCH SỬ BAN ĐẦU
    # =================================

    old_rows = driver.find_elements(
        By.CSS_SELECTOR, '[data-testid="request-row"]'
    )

    old_ids = {
        row.get_attribute("data-request-id")
        for row in old_rows
    }

    print(f"Số yêu cầu trước kiểm thử: {len(old_ids)}")


    # =================================
    # BƯỚC 4: NHẬP DỮ LIỆU VÀO FORM
    # =================================

    # Chọn loại giấy xác nhận
    certificate_type = Select(
        driver.find_element(By.NAME, "certificate_type")
    )

    certificate_type.select_by_value("enrollment")

    # Chọn mục đích sử dụng
    purpose = Select(
        driver.find_element(By.NAME, "purpose")
    )

    purpose.select_by_value("personal_file")

    # Nhập số lượng
    quantity = driver.find_element(By.NAME, "quantity")

    quantity.clear()
    quantity.send_keys("3")

    # Nhập email
    email = driver.find_element(By.NAME, "contact_email")

    email.clear()
    email.send_keys("reset_test@stl.test")

    # Chọn nhận bản điện tử qua email
    delivery_email = driver.find_element(
        By.CSS_SELECTOR, '[data-testid="delivery-email"]'
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});",
        delivery_email
    )

    if not delivery_email.is_selected():
        delivery_email.send_keys(Keys.SPACE)

    # Xác nhận thông tin
    confirm = driver.find_element(
        By.NAME, "confirm_information"
    )

    if not confirm.is_selected():
        confirm.send_keys(Keys.SPACE)

    print("PASS: Đã nhập dữ liệu kiểm thử vào biểu mẫu")


    # =================================
    # BƯỚC 5: KIỂM TRA TRƯỚC RESET
    # =================================

    assert quantity.get_attribute("value") == "3"

    assert email.get_attribute("value") == "reset_test@stl.test"

    assert delivery_email.is_selected()

    assert confirm.is_selected()

    print("PASS: Dữ liệu trước Reset đúng như mong đợi")


    # =================================
    # BƯỚC 6: NHẤN NÚT RESET
    # =================================

    reset_button = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[data-testid="reset-form"]')
        )
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});",
        reset_button
    )

    wait.until(
        lambda d: (
            reset_button.is_displayed()
            and reset_button.is_enabled()
        )
    )

    # Kích hoạt nút bằng bàn phím
    reset_button.send_keys(Keys.ENTER)

    print("PASS: Đã thực hiện thao tác Reset")


    # =================================
    # BƯỚC 7: CHỜ FORM RESET
    # =================================

    wait.until(
        lambda d: (
            d.find_element(
                By.NAME, "quantity"
            ).get_attribute("value") != "3"
            and
            d.find_element(
                By.NAME, "contact_email"
            ).get_attribute("value") != "reset_test@stl.test"
        )
    )


    # =================================
    # BƯỚC 8: KIỂM TRA SAU RESET
    # =================================

    quantity_after = driver.find_element(
        By.NAME, "quantity"
    )

    email_after = driver.find_element(
        By.NAME, "contact_email"
    )

    delivery_after = driver.find_element(
        By.CSS_SELECTOR, '[data-testid="delivery-email"]'
    )

    confirm_after = driver.find_element(
        By.NAME, "confirm_information"
    )

    assert quantity_after.get_attribute("value") != "3", (
        "FAIL: Số lượng chưa được reset"
    )

    assert email_after.get_attribute("value") != "reset_test@stl.test", (
        "FAIL: Email chưa được reset"
    )

    assert not delivery_after.is_selected(), (
        "FAIL: Phương thức nhận qua email chưa được reset"
    )

    assert not confirm_after.is_selected(), (
        "FAIL: Checkbox xác nhận chưa được reset"
    )

    print("PASS: Các trường nhập liệu đã được reset")


    # =================================
    # BƯỚC 9: KIỂM TRA LỊCH SỬ
    # =================================

    current_rows = driver.find_elements(
        By.CSS_SELECTOR, '[data-testid="request-row"]'
    )

    current_ids = {
        row.get_attribute("data-request-id")
        for row in current_rows
    }

    assert current_ids == old_ids, (
        "FAIL: Lịch sử yêu cầu đã thay đổi sau khi Reset"
    )

    print("PASS: Lịch sử yêu cầu không thay đổi")


    # =================================
    # BƯỚC 10: KẾT LUẬN
    # =================================

    print("PASS: B2-05-TC02 HOÀN THÀNH")

    driver.save_screenshot(
        str(LOG_DIR / "TC02_success.png")
    )


except Exception as e:

    print("FAIL:", str(e))

    driver.save_screenshot(
        str(LOG_DIR / "TC02_error.png")
    )

    raise


finally:

    driver.quit()
