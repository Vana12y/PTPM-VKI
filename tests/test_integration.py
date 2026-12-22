import unittest
from unittest.mock import Mock, patch

from src.controller import Controller
from src.database import RegistrationDatabase
from src.external_service import AbstractExternalService
from src.user_interface import AbstractUserInterface
from src.validator import RegistrationValidator


class TestControllerIntegration(unittest.TestCase):
    """Интеграционные тесты сквозной работы Controller и изоляции модулей."""

    def setUp(self) -> None:
        self.db = RegistrationDatabase(":memory:")
        self.validator = RegistrationValidator()

    def tearDown(self) -> None:
        self.db.close()

    def test_new_valid_registration_saves_to_db_and_notifies_service(self) -> None:
        ui_stub = Mock(spec=AbstractUserInterface)
        ui_stub.get_registration_data.return_value = ("ivan_2026", "Пароль1!", "Пароль1!")
        service_stub = Mock(spec=AbstractExternalService)
        service_stub.send_result.return_value = True

        controller = Controller(self.validator, self.db, ui_stub, service_stub)
        result, error = controller.run()

        self.assertTrue(result)
        self.assertEqual(error, "")

        saved = self.db.get_record("ivan_2026", "Пароль1!", "Пароль1!")
        self.assertIsNotNone(saved)
        self.assertTrue(saved["auth_result"])

        service_stub.send_result.assert_called_once()
        sent_text = service_stub.send_result.call_args[0][0]
        self.assertIn("успешно", sent_text)

    def test_cached_registration_reads_from_db_without_calling_validator(self) -> None:
        # Заранее сохраняем запись в БД
        self.db.add_record("ivan_2026", "Пароль1!", "Пароль1!", True, "")

        ui_stub = Mock(spec=AbstractUserInterface)
        ui_stub.get_registration_data.return_value = ("ivan_2026", "Пароль1!", "Пароль1!")
        service_stub = Mock(spec=AbstractExternalService)

        with patch.object(self.validator, "validate") as mock_validate:
            controller = Controller(self.validator, self.db, ui_stub, service_stub)
            result, error = controller.run()

            mock_validate.assert_not_called()

        self.assertTrue(result)
        self.assertEqual(error, "")
        service_stub.send_result.assert_called_once()

    def test_invalid_registration_saves_error_and_sends_error_message(self) -> None:
        ui_stub = Mock(spec=AbstractUserInterface)
        ui_stub.get_registration_data.return_value = ("admin", "Пароль1!", "Пароль1!")
        service_stub = Mock(spec=AbstractExternalService)

        controller = Controller(self.validator, self.db, ui_stub, service_stub)
        result, error = controller.run()

        self.assertFalse(result)
        self.assertIn("черном списке", error)

        saved = self.db.get_record("admin", "Пароль1!", "Пароль1!")
        self.assertIsNotNone(saved)
        self.assertFalse(saved["auth_result"])
        self.assertEqual(saved["error_message"], error)

        sent_text = service_stub.send_result.call_args[0][0]
        self.assertIn("Ошибка регистрации", sent_text)

    def test_controller_isolation_with_mocked_database_and_validator(self) -> None:
        ui_stub = Mock(spec=AbstractUserInterface)
        ui_stub.get_registration_data.return_value = ("user_77", "Секрет1!", "Секрет1!")

        db_stub = Mock(spec=RegistrationDatabase)
        db_stub.get_record.return_value = None

        validator_stub = Mock(spec=RegistrationValidator)
        validator_stub.validate.return_value = (True, "")

        service_stub = Mock(spec=AbstractExternalService)

        controller = Controller(validator_stub, db_stub, ui_stub, service_stub)
        result, error = controller.run()

        self.assertEqual((result, error), (True, ""))
        db_stub.get_record.assert_called_once_with("user_77", "Секрет1!", "Секрет1!")
        validator_stub.validate.assert_called_once_with("user_77", "Секрет1!", "Секрет1!")
        db_stub.add_record.assert_called_once_with("user_77", "Секрет1!", "Секрет1!", True, "")
        service_stub.send_result.assert_called_once()


if __name__ == "__main__":
    unittest.main()
