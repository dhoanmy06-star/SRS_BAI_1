from pages.login_page import LoginPage
from pages.certificate_page import CertificatePage


def test_create_certificate(driver):
    # 1. Đăng nhập SV004
    login = LoginPage(driver)
    login.open()
    login.login("sv004", "Lab@12345")

    # 2. Mở trang đăng ký giấy xác nhận
    certificate = CertificatePage(driver)
    certificate.open()

    # 3. Lưu danh sách yêu cầu trước kiểm thử
    old_ids = certificate.get_request_ids()

    # 4. Nhập thông tin đăng ký
    certificate.fill_form(
        certificate_type="enrollment",
        purpose="personal_file",
        quantity=1,
        email="sv004@stl.test",
        delivery_method="email"
    )

    # 5. Gửi yêu cầu
    certificate.submit()

    # 6. Kiểm tra thông báo thành công
    certificate.wait_success()

    # 7. Kiểm tra yêu cầu mới
    new_rows = certificate.get_new_rows(old_ids)

    assert len(new_rows) == 1, (
        f"Mong đợi 1 yêu cầu mới, tìm thấy {len(new_rows)}"
    )

    # 8. Kiểm tra trạng thái
    status = new_rows[0].get_attribute("data-status")

    assert status == "pending", (
        f"Mong đợi pending, nhận được {status}"
    )

    # 9. Lưu ảnh kết quả
    driver.save_screenshot(
    "selenium/logs/B2-07/B2-07-TC01_success.png"
)