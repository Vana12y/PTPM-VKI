import unittest

from src.database import RegistrationDatabase


class TestRegistrationDatabase(unittest.TestCase):
    """Тесты для класса работы с базой данных SQLite."""

    def setUp(self) -> None:
        self.db = RegistrationDatabase(":memory:")

    def tearDown(self) -> None:
        self.db.close()

    def test_add_and_get_record(self) -> None:
        self.db.add_record("ivan_1", "Пароль1!", "Пароль1!", True, "")

        record = self.db.get_record("ivan_1", "Пароль1!", "Пароль1!")
        self.assertEqual(
            record,
            {
                "login": "ivan_1",
                "password": "Пароль1!",
                "password_confirm": "Пароль1!",
                "auth_result": True,
                "error_message": "",
            },
        )

    def test_get_missing_record_returns_none(self) -> None:
        self.assertIsNone(self.db.get_record("nobody", "Пароль1!", "Пароль1!"))

    def test_delete_record_removes_existing_row(self) -> None:
        self.db.add_record("ivan_1", "Пароль1!", "Пароль1!", True, "")

        self.assertTrue(self.db.delete_record("ivan_1", "Пароль1!", "Пароль1!"))
        self.assertIsNone(self.db.get_record("ivan_1", "Пароль1!", "Пароль1!"))
        self.assertFalse(self.db.delete_record("ivan_1", "Пароль1!", "Пароль1!"))


if __name__ == "__main__":
    unittest.main()
