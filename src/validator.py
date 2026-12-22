import re

BLACKLISTED_LOGINS = {
    "admin",
    "administrator",
    "root",
    "user",
    "moderator",
    "support",
    "guest",
    "test",
    "superuser",
    "operator",
}

PHONE_PATTERN = re.compile(r"^\+\d-\d{3}-\d{3}-\d{4}$")
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9-.]+$")
SIMPLE_LOGIN_PATTERN = re.compile(r"^[A-Za-z0-9_]{5,}$")

CYRILLIC_UPPER = set("АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ")
CYRILLIC_LOWER = set("абвгдеёжзийклмнопрстуфхцчшщъыьэюя")
DIGITS = set("0123456789")
SPECIAL_CHARS = set("!@#$%^&*()_+-=[]{}|;':\",./<>?~`№")


class RegistrationValidator:
    """Класс валидации данных пользователя (из ЛР №1, Вариант 2)."""

    @staticmethod
    def validate(login: str, password: str, confirm_password: str) -> tuple[bool, str]:
        if not isinstance(login, str) or not isinstance(password, str) or not isinstance(confirm_password, str):
            return False, "Все входные параметры должны быть строками"

        clean_login = login.strip()
        if not clean_login:
            return False, "Логин не может быть пустым"

        if clean_login.lower() in BLACKLISTED_LOGINS:
            return False, "Этот логин находится в черном списке"

        is_phone = bool(PHONE_PATTERN.match(clean_login))
        is_email = bool(EMAIL_PATTERN.match(clean_login)) and ".." not in clean_login
        if not is_phone and not is_email:
            if len(clean_login) < 5:
                return False, "Логин должен содержать минимум 5 символов"
            if not SIMPLE_LOGIN_PATTERN.match(clean_login):
                return False, "Логин может содержать только латиницу, цифры и знак '_'"

        if not password:
            return False, "Пароль не может быть пустым"
        if len(password) < 7:
            return False, "Пароль должен содержать минимум 7 символов"

        allowed = CYRILLIC_UPPER | CYRILLIC_LOWER | DIGITS | SPECIAL_CHARS
        if any(ch not in allowed for ch in password):
            return False, "Пароль должен состоять только из кириллицы, цифр и спецсимволов"
        if not any(ch in CYRILLIC_UPPER for ch in password):
            return False, "В пароле должна быть хотя бы одна заглавная буква кириллицы"
        if not any(ch in CYRILLIC_LOWER for ch in password):
            return False, "В пароле должна быть хотя бы одна строчная буква кириллицы"
        if not any(ch in DIGITS for ch in password):
            return False, "В пароле должна быть хотя бы одна цифра"
        if not any(ch in SPECIAL_CHARS for ch in password):
            return False, "В пароле должен быть хотя бы один спецсимвол"

        if password != confirm_password:
            return False, "Пароль и подтверждение пароля не совпадают"

        return True, ""
