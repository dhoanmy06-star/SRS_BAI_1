# B1-08 (TV1): chay hoi quy toan bo Bai 1, luu log va bang tong hop.
# Dung: mo PowerShell tai thu muc du an roi chay
#   powershell -ExecutionPolicy Bypass -File .\chay_hoi_quy_bai1.ps1
New-Item -ItemType Directory -Force -Path ket_qua | Out-Null
$t = Get-Date -Format "yyyyMMdd_HHmmss"
php -v | Tee-Object "ket_qua\bai1_$t.log"
php artisan --version | Tee-Object "ket_qua\bai1_$t.log" -Append
php artisan test tests/Regression --log-junit "ket_qua\bai1_$t.xml" | Tee-Object "ket_qua\bai1_$t.log" -Append
python tong_hop_ket_qua.py "ket_qua\bai1_$t.xml" "ket_qua\bai1_$t.csv"
