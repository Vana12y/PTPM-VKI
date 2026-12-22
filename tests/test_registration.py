import unittest

from src.registration import RegistrationValidator, mask_password


class TestRegistrationValidator(unittest.TestCase):
    """Юнит-тесты для проверки регистрации (Лабораторная работа №1, Вариант 2)."""

    def test_valid_string_login_succeeds(self):
        ok, message = RegistrationValidator.validate("ivan_2026", "Пароль1!", "Пароль1!")
        self.assertTrue(ok)
        self.assertEqual(message, "")

    def test_valid_phone_login_succeeds(self):
        ok, message = RegistrationValidator.validate("+7-999-123-4567", "Секрет9#", "Секрет9#")
        self.assertTrue(ok)
        self.assertEqual(message, "")

    def test_valid_email_login_succeeds(self):
        ok, message = RegistrationValidator.validate("student@example.com", "Тест123!", "Тест123!")
        self.assertTrue(ok)
        self.assertEqual(message, "")

    def test_empty_login_fails(self):
        ok, message = RegistrationValidator.validate("   ", "Пароль1!", "Пароль1!")
        self.assertFalse(ok)
        self.assertIn("пустым", message)

    def test_blacklisted_login_case_insensitive_fails(self):
        ok, message = RegistrationValidator.validate("Admin", "Пароль1!", "Пароль1!")
        self.assertFalse(ok)
        self.assertIn("черном списке", message)

    def test_short_string_login_fails(self):
        ok, message = RegistrationValidator.validate("user", "Пароль1!", "Пароль1!")
        # "user" в черном списке, поэтому проверим другой короткий логин
        ok, message = RegistrationValidator.validate("abc1", "Пароль1!", "Пароль1!")
        self.assertFalse(ok)
        self.assertIn("5 символов", message)

    def test_login_boundary_five_chars_succeeds(self):
        ok, message = RegistrationValidator.validate("abc_5", "Пароль1!", "Пароль1!")
        self.assertTrue(ok)
        self.assertEqual(message, "")

    def test_login_with_cyrillic_or_spaces_fails(self):
        ok, message = RegistrationValidator.validate("иван_1", "Пароль1!", "Пароль1!")
        self.assertFalse(ok)
        self.assertIn("латиницу", message)

    def test_short_password_fails(self):
        ok, message = RegistrationValidator.validate("ivan_2026", "Пар1!", "Пар1!")
        self.assertFalse(ok)
        self.assertIn("7 символов", message)

    def test_password_boundary_seven_chars_succeeds(self):
        ok, message = RegistrationValidator.validate("ivan_2026", "Парол1!", "Парол1!")
        self.assertTrue(ok)
        self.assertEqual(message, "")

    def test_password_with_latin_letters_fails(self):
        ok, message = RegistrationValidator.validate("ivan_2026", "Passпароль1!", "Passпароль1!")
        self.assertFalse(ok)
        self.assertIn("кириллицы", message)

    def test_password_without_uppercase_fails(self):
        ok, message = RegistrationValidator.validate("ivan_2026", "пароль1!", "пароль1!")
        self.assertFalse(ok)
        self.assertIn("заглавная", message)

    def test_password_without_lowercase_fails(self):
        ok, message = RegistrationValidator.validate("ivan_2026", "ПАРОЛЬ1!", "ПАРОЛЬ1!")
        self.assertFalse(ok)
        self.assertIn("строчная", message)

    def test_password_without_digit_or_special_char_fails(self):
        ok_digit, msg_digit = RegistrationValidator.validate("ivan_2026", "Пароль!!", "Пароль!!")
        self.assertFalse(ok_digit)
        self.assertIn("цифра", msg_digit)

        ok_spec, msg_spec = RegistrationValidator.validate("ivan_2026", "Пароль12", "Пароль12")
        self.assertFalse(ok_spec)
        self.assertIn("спецсимвол", msg_spec)

    def test_password_mismatch_fails(self):
        ok, message = RegistrationValidator.validate("ivan_2026", "Пароль1!", "Другой1!")
        self.assertFalse(ok)
        self.assertIn("не совпадают", message)

    def test_mask_password_consistency_and_hiding(self):
        mask1 = mask_password("Пароль1!")
        mask2 = mask_password("Пароль1!")
        mask3 = mask_password("Другой1!")

        self.assertEqual(mask1, mask2)
        self.assertNotEqual(mask1, mask3)
        self.assertNotIn("Пароль1!", mask1)


if __name__ == "__main__":
    unittest.main()
