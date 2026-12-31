from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from pathlib import Path


# ==============================
# CẤU HÌNH
# ==============================

BASE_URL = "http://127.0.0.1:8000"
USERNAME = "sv001"
PASSWORD = "Lab@12345"
EMAIL = "sv001@stl.test"

LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)


# ==============================
# KHỞI TẠO TRÌNH DUYỆT
# ==============================

driver = webdriver.Chrome()
wait = WebDriverWait(driver, 15)

try:
    # 1. MỞ TRANG ĐĂNG NHẬP
    driver.get(f"{BASE_URL}/login")

    # 2. ĐĂNG NHẬP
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

    # 3. MỞ TRANG ĐĂNG KÝ GIẤY XÁC NHẬN
    driver.get(f"{BASE_URL}/certificates")

    wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[data-testid="certificate-request-form"]')
        )
    )

    # 4. LƯU DANH SÁCH YÊU CẦU TRƯỚC KIỂM THỬ
    old_rows = driver.find_elements(
        By.CSS_SELECTOR, '[data-testid="request-row"]'
    )

    old_ids = {
        row.get_attribute("data-request-id")
        for row in old_rows
    }

    print(f"Số yêu cầu trước kiểm thử: {len(old_ids)}")

    # 5. CHỌN LOẠI GIẤY XÁC NHẬN
    certificate_type = Select(
        driver.find_element(By.NAME, "certificate_type")
    )
    certificate_type.select_by_value("enrollment")

    # 6. CHỌN MỤC ĐÍCH SỬ DỤNG
    purpose = Select(
        driver.find_element(By.NAME, "purpose")
    )
    purpose.select_by_value("personal_file")

    # 7. NHẬP SỐ LƯỢNG
    quantity = driver.find_element(By.NAME, "quantity")
    quantity.clear()
    quantity.send_keys("1")

    # 8. NHẬP EMAIL
    email = driver.find_element(By.NAME, "contact_email")
    email.clear()
    email.send_keys(EMAIL)

    # 9. CHỌN NHẬN BẢN ĐIỆN TỬ QUA EMAIL
    delivery_email = wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, '[data-testid="delivery-email"]')
        )
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});",
        delivery_email
    )

    wait.until(
        lambda d: delivery_email.is_displayed()
        and delivery_email.is_enabled()
    )

    # Dùng bàn phím để chọn radio, tránh phần tử khác che vùng click
    delivery_email.send_keys(Keys.SPACE)

    assert delivery_email.is_selected(), (
        "Không chọn được phương thức nhận qua email"
    )

    print("PASS: Đã chọn nhận giấy qua email")

    # 10. XÁC NHẬN THÔNG TIN
    confirm = driver.find_element(
        By.NAME, "confirm_information"
    )

    if not confirm.is_selected():
        confirm.send_keys(Keys.SPACE)

    assert confirm.is_selected(), "Chưa xác nhận thông tin"
    print("PASS: Đã xác nhận thông tin")

    # 11. NHẤN GỬI YÊU CẦU
    submit_button = wait.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, '[data-testid="submit-request"]')
        )
    )

    submit_button.send_keys(Keys.ENTER)

    # 12. KIỂM TRA THÔNG BÁO THÀNH CÔNG
    success_message = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[data-testid="success-message"]')
        )
    )

    print("PASS: Hệ thống hiển thị thông báo thành công")

    # 13. KIỂM TRA YÊU CẦU MỚI TRONG LỊCH SỬ
    def get_new_rows(driver):
        rows = driver.find_elements(
            By.CSS_SELECTOR, '[data-testid="request-row"]'
        )

        return [
            row for row in rows
            if row.get_attribute("data-request-id") not in old_ids
        ]

    new_rows = wait.until(
        lambda d: get_new_rows(d) if get_new_rows(d) else False
    )

    assert len(new_rows) == 1, (
        f"Mong đợi tạo đúng 1 yêu cầu mới, "
        f"nhưng tìm thấy {len(new_rows)}"
    )

    new_request = new_rows[0]

    # 14. KIỂM TRA TRẠNG THÁI PENDING
    status = new_request.get_attribute("data-status")

    assert status == "pending", (
        f"Trạng thái không đúng. Mong đợi pending, nhận được {status}"
    )

    print("PASS: Tạo đúng 1 yêu cầu mới")
    print("PASS: Trạng thái yêu cầu là pending")
    print("PASS: B2-05-TC01 HOÀN THÀNH")

    # LƯU ẢNH KẾT QUẢ
    driver.save_screenshot(
        str(LOG_DIR / "TC01_success.png")
    )

except Exception as e:
    print("FAIL:", str(e))

    # LƯU ẢNH KHI KIỂM THỬ THẤT BẠI
    driver.save_screenshot(
        str(LOG_DIR / "TC01_error.png")
    )

    raise

finally:
    driver.quit()
