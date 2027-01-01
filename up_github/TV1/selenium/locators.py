"""Noi DUY NHAT can sua neu HTML cua UniPortal khac du kien.

Da doi chieu voi giao dien trong source.rar (starter). Neu giao dien doi, sua o day.
"""
PROFILE = {
    "email": "[name=email], [name=contact_email]",
    "phone": "[name=phone], [name=phone_number], [name=contact_phone]",
    "address": "[name=address], [name=contact_address]",
    "preferred": "[name=preferred_contact], [name=preferred_contact_method], [name=contact_method]",
    "emergency_name": "[name=emergency_contact_name], [name=emergency_name]",
    "emergency_phone": "[name=emergency_contact_phone], [name=emergency_phone]",
}

# Ten truong chi doc duoc gui them de thu ghi de (PF02): {ten truong: gia tri gia}
READONLY_TAMPER = {
    "student_code": "HACK001", "code": "HACK001", "full_name": "Ten Bi Sua", "name": "Ten Bi Sua",
    "date_of_birth": "1990-01-01", "birth_date": "1990-01-01", "dob": "1990-01-01",
    "faculty": "Khoa Bi Sua", "department": "Khoa Bi Sua", "major": "Khoa Bi Sua",
    "cohort": "1999", "course_year": "1999",
    "credit_balance": "999999999", "tuition_balance": "999999999", "balance": "999999999",
}

# Cookie ghi nho cua Laravel co ten bat dau bang tien to nay
REMEMBER_COOKIE_PREFIX = "remember_"
