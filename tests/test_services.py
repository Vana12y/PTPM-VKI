import io
import unittest
from unittest.mock import patch

from src.external_service import AbstractExternalService, EmailNotificationService
from src.user_interface import AbstractUserInterface, ConsoleUserInterface


class TestInterfacesAndServices(unittest.TestCase):
    """Тесты для пользовательского интерфейса и имитации внешнего сервиса."""

    def test_abstract_classes_cannot_be_instantiated(self) -> None:
        with self.assertRaises(TypeError):
            AbstractUserInterface()

        with self.assertRaises(TypeError):
            AbstractExternalService()

    @patch("builtins.input", side_effect=["ivan_2026", "Пароль1!", "Пароль1!"])
    def test_console_ui_reads_three_fields(self, mock_input) -> None:
        ui = ConsoleUserInterface()

        data = ui.get_registration_data()

        self.assertEqual(data, ("ivan_2026", "Пароль1!", "Пароль1!"))
        self.assertEqual(mock_input.call_count, 3)

    @patch("sys.stdout", new_callable=io.StringIO)
    def test_email_service_sends_notification(self, fake_stdout: io.StringIO) -> None:
        service = EmailNotificationService()

        sent = service.send_result("Тестовое сообщение")

        self.assertTrue(sent)
        self.assertIn("Тестовое сообщение", fake_stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
