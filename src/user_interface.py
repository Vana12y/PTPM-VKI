from abc import ABC, abstractmethod


class AbstractUserInterface(ABC):
    """Абстрактный интерфейс для получения данных от пользователя."""

    @abstractmethod
    def get_registration_data(self) -> tuple[str, str, str]:
        """Запрашивает логин, пароль и подтверждение пароля."""


class ConsoleUserInterface(AbstractUserInterface):
    """Консольный интерфейс ввода данных пользователя через input()."""

    def get_registration_data(self) -> tuple[str, str, str]:
        login = input("Введите логин: ")
        password = input("Введите пароль: ")
        confirm_password = input("Подтвердите пароль: ")
        return login, password, confirm_password
