from abc import ABC, abstractmethod


class AbstractExternalService(ABC):
    """Абстрактный интерфейс сторонней зависимости (например, email-сервера)."""

    @abstractmethod
    def send_result(self, result_message: str) -> bool:
        """Отправляет строку с результатом во внешний сервис."""


class EmailNotificationService(AbstractExternalService):
    """Имитация отправки результата регистрации по электронной почте."""

    def send_result(self, result_message: str) -> bool:
        print(f"[EmailService] Отправлено сообщение: {result_message}")
        return True
