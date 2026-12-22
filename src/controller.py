from src.database import RegistrationDatabase
from src.external_service import AbstractExternalService
from src.user_interface import AbstractUserInterface
from src.validator import RegistrationValidator


class Controller:
    """Контроллер, объединяющий интерфейс ввода, БД, валидацию и внешний сервис."""

    def __init__(
        self,
        validator: RegistrationValidator,
        database: RegistrationDatabase,
        user_interface: AbstractUserInterface,
        external_service: AbstractExternalService,
    ) -> None:
        self.validator = validator
        self.database = database
        self.user_interface = user_interface
        self.external_service = external_service

    def run(self) -> tuple[bool, str]:
        """Выполняет сквозной сценарий регистрации и возвращает (успех, ошибка)."""
        login, password, confirm_password = self.user_interface.get_registration_data()

        cached = self.database.get_record(login, password, confirm_password)
        if cached is not None:
            auth_result = cached["auth_result"]
            error_message = cached["error_message"]
        else:
            auth_result, error_message = self.validator.validate(
                login, password, confirm_password
            )
            self.database.add_record(
                login, password, confirm_password, auth_result, error_message
            )

        if auth_result:
            status_text = f"Регистрация пользователя '{login}' прошла успешно"
        else:
            status_text = f"Ошибка регистрации пользователя '{login}': {error_message}"

        self.external_service.send_result(status_text)
        return auth_result, error_message
