import hashlib
import re

# Список запрещенных логинов (проверяется без учета регистра)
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

# Регулярные выражения для форматов логина
PHONE_PATTERN = re.compile(r"^\+\d-\d{3}-\d{3}-\d{4}$")
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9-.]+$")
SIMPLE_LOGIN_PATTERN = re.compile(r"^[A-Za-z0-9_]{5,}$")

CYRILLIC_UPPER = set("АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ")
CYRILLIC_LOWER = set("абвгдеёжзийклмнопрстуфхцчшщъыьэюя")
DIGITS = set("0123456789")
SPECIAL_CHARS = set("!@#$%^&*()_+-=[]{}|;':\",./<>?~`№")


def mask_password(password: str) -> str:
    """Маскирует пароль для безопасной записи в лог.

    Одинаковые пароли дают одинаковую маску, разные — разную.
    """
    if not isinstance(password, str):
        return "<invalid>"
    if password == "":
        return "<empty>"

    # Берем короткий SHA-256 хэш, чтобы в логах нельзя было узнать сам пароль,
    # но при этом можно было понять, совпадают ли пароль и подтверждение
    short_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()[:8]
    return f"***[{short_hash}]"


class RegistrationValidator:
    """Проверка логина, пароля и подтверждения пароля при регистрации."""

    @staticmethod
    def _validate_login(login: str) -> str:
        clean_login = login.strip()
        if not clean_login:
            return "Логин не может быть пустым"

        if clean_login.lower() in BLACKLISTED_LOGINS:
            return "Этот логин находится в черном списке"

        # Если это телефон или email — считаем формат корректным
        if PHONE_PATTERN.match(clean_login):
            return ""
        if EMAIL_PATTERN.match(clean_login) and ".." not in clean_login:
            return ""

        # Иначе проверяем как обычный строковый логин
        if len(clean_login) < 5:
            return "Логин должен содержать минимум 5 символов"

        if not SIMPLE_LOGIN_PATTERN.match(clean_login):
            return "Логин может содержать только латиницу, цифры и знак '_'"

        return ""

    @staticmethod
    def _validate_password(password: str) -> str:
        if not password:
            return "Пароль не может быть пустым"

        if len(password) < 7:
            return "Пароль должен содержать минимум 7 символов"

        allowed = CYRILLIC_UPPER | CYRILLIC_LOWER | DIGITS | SPECIAL_CHARS
        for ch in password:
            if ch not in allowed:
                return "Пароль должен состоять только из кириллицы, цифр и спецсимволов"

        if not any(ch in CYRILLIC_UPPER for ch in password):
            return "В пароле должна быть хотя бы одна заглавная буква кириллицы"

        if not any(ch in CYRILLIC_LOWER for ch in password):
            return "В пароле должна быть хотя бы одна строчная буква кириллицы"

        if not any(ch in DIGITS for ch in password):
            return "В пароле должна быть хотя бы одна цифра"

        if not any(ch in SPECIAL_CHARS for ch in password):
            return "В пароле должен быть хотя бы один спецсимвол"

        return ""

    @classmethod
    def validate(cls, login: str, password: str, confirm_password: str) -> tuple[bool, str]:
        """Проверяет учетные данные при регистрации.

        Возвращает (True, "") при успехе или (False, "причина ошибки").
        """
        if not isinstance(login, str) or not isinstance(password, str) or not isinstance(confirm_password, str):
            return False, "Все входные параметры должны быть строками"

        login_error = cls._validate_login(login)
        if login_error:
            return False, login_error

        password_error = cls._validate_password(password)
        if password_error:
            return False, password_error

        if password != confirm_password:
            return False, "Пароль и подтверждение пароля не совпадают"

        return True, ""
