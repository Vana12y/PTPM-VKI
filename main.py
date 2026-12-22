import logging
import os
import sys

from src.validator import RegistrationValidator, mask_password


def setup_logging() -> None:
    """Настраивает логирование одновременно в консоль и в файл logs/app.log."""
    os.makedirs("logs", exist_ok=True)

    log_format = "%(asctime)s | [%(levelname)-7s] | %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    logging.basicConfig(
        level=logging.DEBUG,
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler("logs/app.log", encoding="utf-8"),
        ],
    )


def register_user(login: str, password: str, confirm_password: str) -> tuple[bool, str]:
    """Выполняет проверку регистрации и логирует результат с маскированием паролей."""
    masked_pass = mask_password(password)
    masked_confirm = mask_password(confirm_password)

    try:
        success, message = RegistrationValidator.validate(login, password, confirm_password)
        if success:
            logging.info(
                "Успешная регистрация | login=%r, password=%s, confirm=%s | result=%s",
                login,
                masked_pass,
                masked_confirm,
                success,
            )
        else:
            logging.warning(
                "Ошибка регистрации | login=%r, password=%s, confirm=%s | reason=%s",
                login,
                masked_pass,
                masked_confirm,
                message,
            )
        return success, message
    except Exception:
        logging.exception(
            "Непредвиденный сбой при проверке регистрации | login=%r, password=%s, confirm=%s",
            login,
            masked_pass,
            masked_confirm,
        )
        return False, "Внутренняя ошибка при проверке данных"


def main() -> None:
    setup_logging()
    logging.info("Приложение регистрации запущено")

    # Несколько примеров проверки разных сценариев
    samples = [
        ("ivan_2026", "Пароль1!", "Пароль1!"),
        ("+7-999-123-4567", "Секрет9#", "Секрет9#"),
        ("user@example.com", "Кириллица1!", "Кириллица1!"),
        ("admin", "Пароль1!", "Пароль1!"),
        ("ivan_2026", "Password1!", "Password1!"),
        ("ivan_2026", "Пароль1!", "Другой1!"),
    ]

    for login, password, confirm in samples:
        ok, err = register_user(login, password, confirm)
        print(f"Логин: {login} -> ({ok}, {err!r})")


if __name__ == "__main__":
    main()
