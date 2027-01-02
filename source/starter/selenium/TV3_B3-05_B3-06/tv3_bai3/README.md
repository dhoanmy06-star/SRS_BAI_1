# TV3 - B3-05 (tim kiem lop) va B3-06 (tu choi dang ky)
Chep thu muc tv3_bai3 vao starter/selenium/ cua BAN SAO danh cho bai 3.

## Terminal 1: web (tai thu muc starter)
    # .env: DB_DATABASE=software_testing_lab_bai3   (da CREATE DATABASE truoc)
    php artisan config:clear
    php artisan migrate --seed
    php artisan serve --port=8003

## Terminal 2: test
    python -m venv venv
    venv\Scripts\activate
    cd selenium\tv3_bai3
    pip install -r requirements.txt
    # sua config.ini: mat khau MySQL, browser = chrome hoac firefox
    pytest --junitxml=logs/b3_tv3.xml | Tee-Object logs/b3_tv3_pytest.log

Chay rieng: pytest test_b3_05_search.py   |   pytest -k "TC-RG or rg07"
Ket qua: logs/ (ket_qua.csv, log chi tiet) va screenshots/. Moi lan chay se GHI DE.
