
import threading
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC


# =====================================
# CẤU HÌNH
# =====================================

BASE_URL = "http://127.0.0.1:8000"

USERNAME = "sv003"
PASSWORD = "Lab@12345"

SELECTOR_ROW = '[data-testid="request-row"]'
SELECTOR_SUBMIT = '[data-testid="submit-request"]'

# Đồng bộ để hai phiên cùng gửi yêu cầu
barrier = threading.Barrier(2)

results = []
errors = []
lock = threading.Lock()


# =====================================
# HÀM ĐẾM YÊU CẦU
# =====================================

def count_requests(driver):
    rows = driver.find_elements(
        By.CSS_SELECTOR,
        SELECTOR_ROW
    )
    return len(rows)


# =====================================
# HÀM THỰC HIỆN TRÊN MỖI PHIÊN
# =====================================

def run_session(session_name):

    driver = None

    try:
        driver = webdriver.Chrome()
        wait = WebDriverWait(driver, 30)

        # ---------------------------------
        # BƯỚC 1: ĐĂNG NHẬP
        # ---------------------------------

        driver.get(BASE_URL + "/login")

        username = wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, '[data-testid="login-username"]')
            )
        )

        password = driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="login-password"]'
        )

        username.send_keys(USERNAME)
        password.send_keys(PASSWORD)

        driver.find_element(
            By.CSS_SELECTOR,
            '[data-testid="login-submit"]'
        ).click()

        wait.until(EC.url_contains("/dashboard"))

        print(f"PASS: {session_name} đăng nhập thành công")

        # ---------------------------------
        # BƯỚC 2: MỞ TRANG ĐĂNG KÝ
        # ---------------------------------

        driver.get(BASE_URL + "/certificates")

        wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, '[data-testid="certificate-request-form"]')
            )
        )

        print(f"PASS: {session_name} mở trang đăng ký")

        # ---------------------------------
        # BƯỚC 3: NHẬP THÔNG TIN
        # ---------------------------------

        Select(
            driver.find_element(By.NAME, "certificate_type")
        ).select_by_value("enrollment")

        Select(
            driver.find_element(By.NAME, "purpose")
        ).select_by_value("personal_file")

        quantity = driver.find_element(By.NAME, "quantity")
        quantity.clear()
        quantity.send_keys("1")

        email = driver.find_element(
            By.NAME,
            "contact_email"
        )

        email.clear()
        email.send_keys("sv003@stl.test")

        delivery = driver.find_element(
            By.CSS_SELECTOR,
            'input[name="delivery_method"][value="email"]'
        )

        driver.execute_script(
            "arguments[0].click();",
            delivery
        )

        confirm = driver.find_element(
            By.NAME,
            "confirm_information"
        )

        if not confirm.is_selected():
            driver.execute_script(
                "arguments[0].click();",
                confirm
            )

        print(f"PASS: {session_name} đã nhập thông tin")

        # ---------------------------------
        # BƯỚC 4: CHỜ HAI PHIÊN SẴN SÀNG
        # ---------------------------------

        submit_button = wait.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, SELECTOR_SUBMIT)
            )
        )

        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            submit_button
        )

        time.sleep(1)

        print(f"READY: {session_name} chờ gửi yêu cầu")

        # Cả hai phiên phải đến đây trước khi tiếp tục
        barrier.wait(timeout=60)

        # ---------------------------------
        # BƯỚC 5: GỬI YÊU CẦU
        # ---------------------------------

        submit_button.send_keys(Keys.ENTER)

        print(f"SEND: {session_name} đã gửi yêu cầu")

        # ---------------------------------
        # BƯỚC 6: KIỂM TRA KẾT QUẢ
        # ---------------------------------

        def get_result(d):

            success = d.find_elements(
                By.CSS_SELECTOR,
                '[data-testid="success-message"]'
            )

            error = d.find_elements(
                By.CSS_SELECTOR,
                '[data-testid="error-message"]'
            )

            if success and success[0].is_displayed():
                return ("success", "")

            if error and error[0].is_displayed():
                return (
                    "error",
                    error[0].get_attribute("data-code")
                )

            return False

        result = wait.until(get_result)

        with lock:
            results.append({
                "session": session_name,
                "result": result[0],
                "code": result[1]
            })

        if result[0] == "success":
            print(f"PASS: {session_name} đăng ký thành công")

        elif result[1] == "CERT_REQUEST_DUPLICATE":
            print(
                f"PASS: {session_name} bị từ chối đăng ký trùng"
            )

        else:
            raise AssertionError(
                f"{session_name} nhận mã lỗi không mong đợi: {result[1]}"
            )

    except Exception as e:

        with lock:
            errors.append(f"{session_name}: {str(e)}")

        print(f"FAIL: {session_name}: {e}")

    finally:

        if driver:
            driver.quit()


# =====================================
# CHƯƠNG TRÌNH CHÍNH
# =====================================

# Khởi tạo hai luồng, mỗi luồng một trình duyệt
thread1 = threading.Thread(
    target=run_session,
    args=("Phiên 1",)
)

thread2 = threading.Thread(
    target=run_session,
    args=("Phiên 2",)
)

print("Bắt đầu kiểm thử đồng thời TC06...")

thread1.start()
thread2.start()

thread1.join()
thread2.join()


# =====================================
# KIỂM TRA KẾT QUẢ
# =====================================

if errors:
    print("\nFAIL: Có lỗi trong quá trình kiểm thử")

    for error in errors:
        print(error)

    raise AssertionError("TC06 có lỗi")


success_count = sum(
    1 for item in results
    if item["result"] == "success"
)

duplicate_count = sum(
    1 for item in results
    if item["result"] == "error"
    and item["code"] == "CERT_REQUEST_DUPLICATE"
)

print("\n========== TỔNG KẾT TC06 ==========")

print("Số phiên đăng ký thành công:", success_count)
print("Số phiên bị từ chối trùng:", duplicate_count)

if success_count == 1 and duplicate_count == 1:

    print("PASS: Chỉ một yêu cầu được tạo thành công")
    print("PASS: Yêu cầu còn lại bị từ chối do trùng")
    print("PASS: B2-05-TC06 HOÀN THÀNH")

else:

    print("FAIL: Kết quả không đúng mong đợi")

    raise AssertionError(
        "Hai phiên không đảm bảo chỉ tạo một yêu cầu"
    )
