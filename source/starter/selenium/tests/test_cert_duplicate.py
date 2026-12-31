
from pages.login_page import LoginPage
from pages.certificate_page import CertificatePage
from pathlib import Path


def test_duplicate_certificate(driver):
    # 1. Đăng nhập SV004
    login = LoginPage(driver)
    login.open()
    login.login("sv004", "Lab@12345")

    print("PASS: Đăng nhập thành công")

    # 2. Mở trang đăng ký giấy xác nhận
    certificate = CertificatePage(driver)
    certificate.open()

    print("PASS: Mở trang đăng ký giấy xác nhận")

    # 3. Lưu danh sách yêu cầu ban đầu
    old_ids = certificate.get_request_ids()
    count_before = len(old_ids)

    print("Số yêu cầu trước kiểm thử:", count_before)

    # 4. Nhập yêu cầu trùng
    certificate.fill_form(
        certificate_type="enrollment",
        purpose="personal_file",
        quantity=1,
        email="sv004@stl.test",
        delivery_method="email"
    )

    print("PASS: Đã nhập thông tin yêu cầu trùng")

    # 5. Gửi yêu cầu
    certificate.submit()

    # 6. Kiểm tra thông báo lỗi
    error_message = certificate.wait_error()

    error_code = error_message.get_attribute("data-code")

    assert error_code == "CERT_REQUEST_DUPLICATE", (
        f"Sai mã lỗi. Nhận được: {error_code}"
    )

    print("PASS: Hệ thống phát hiện yêu cầu đăng ký trùng")

    # 7. Kiểm tra không tạo thêm yêu cầu
    new_ids = certificate.get_request_ids()
    count_after = len(new_ids)

    print("Số yêu cầu sau kiểm thử:", count_after)

    assert old_ids == new_ids, (
        "FAIL: Danh sách yêu cầu đã thay đổi"
    )

    print("PASS: Không tạo thêm yêu cầu trùng")

    # 8. Lưu ảnh kết quả
    log_dir = (
        Path(__file__).resolve().parents[1]
        / "logs"
        / "B2-07"
    )
    log_dir.mkdir(parents=True, exist_ok=True)

    driver.save_screenshot(
        str(log_dir / "B2-07-TC02_success.png")
    )

    print("PASS: B2-07-TC02 HOÀN THÀNH")
