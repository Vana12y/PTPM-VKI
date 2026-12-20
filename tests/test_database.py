import unittest

from src.database import DatabaseRepository


class TestDatabaseRepository(unittest.TestCase):
    def setUp(self) -> None:
        # Для каждого теста создается чистая база данных в памяти
        self.repo = DatabaseRepository(":memory:")

    def tearDown(self) -> None:
        self.repo.close()

    # --- Тесты для метода add ---

    def test_add_valid_comment_returns_true(self) -> None:
        result = self.repo.add(1, "ivan", "<p>Привет, мир!</p>")

        self.assertTrue(result)
        saved = self.repo.get_by_id(1)
        self.assertEqual(
            saved,
            {"id": 1, "name": "ivan", "message": "<p>Привет, мир!</p>"},
        )

    def test_add_duplicate_id_raises_value_error(self) -> None:
        self.repo.add(10, "alice", "Первое сообщение")

        with self.assertRaises(ValueError):
            self.repo.add(10, "bob", "Дубликат ID")

    def test_add_boundary_lengths_succeeds(self) -> None:
        max_name = "a" * DatabaseRepository.MAX_NAME_LENGTH
        max_message = "b" * DatabaseRepository.MAX_MESSAGE_LENGTH

        result = self.repo.add(2, max_name, max_message)

        self.assertTrue(result)
        saved = self.repo.get_by_id(2)
        self.assertEqual(len(saved["name"]), 256)
        self.assertEqual(len(saved["message"]), 8096)

    def test_add_invalid_lengths_and_types_raise_errors(self) -> None:
        # Превышение длины логина и текста
        with self.assertRaises(ValueError):
            self.repo.add(1, "a" * 257, "Текст")

        with self.assertRaises(ValueError):
            self.repo.add(2, "user", "b" * 8097)

        # Пустые строки
        with self.assertRaises(ValueError):
            self.repo.add(3, "   ", "Текст")

        with self.assertRaises(ValueError):
            self.repo.add(4, "user", "   ")

        # Некорректные типы данных
        with self.assertRaises(TypeError):
            self.repo.add("not_int", "user", "Текст")

        with self.assertRaises(TypeError):
            self.repo.add(True, "user", "Текст")

        with self.assertRaises(TypeError):
            self.repo.add(5, 12345, "Текст")

        with self.assertRaises(TypeError):
            self.repo.add(6, "user", None)

    # --- Тесты для метода get_by_id ---

    def test_get_by_id_returns_existing_record(self) -> None:
        self.repo.add(100, "maria", "Тестовое сообщение")

        record = self.repo.get_by_id(100)

        self.assertEqual(
            record,
            {"id": 100, "name": "maria", "message": "Тестовое сообщение"},
        )

    def test_get_by_id_missing_returns_none(self) -> None:
        self.assertIsNone(self.repo.get_by_id(999))

    def test_get_by_id_invalid_type_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            self.repo.get_by_id("100")

    # --- Тесты для метода get_by_name ---

    def test_get_by_name_returns_all_user_comments(self) -> None:
        self.repo.add(1, "alice", "Первый пост")
        self.repo.add(2, "bob", "Пост другого пользователя")
        self.repo.add(3, "alice", "Второй пост")

        alice_comments = self.repo.get_by_name("alice")

        self.assertEqual(
            alice_comments,
            [
                {"id": 1, "name": "alice", "message": "Первый пост"},
                {"id": 3, "name": "alice", "message": "Второй пост"},
            ],
        )

    def test_get_by_name_unknown_user_returns_empty_list(self) -> None:
        self.repo.add(1, "alice", "Текст")

        self.assertEqual(self.repo.get_by_name("unknown"), [])

    def test_get_by_name_invalid_type_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            self.repo.get_by_name(123)

    # --- Тесты для метода update ---

    def test_update_existing_comment_succeeds(self) -> None:
        self.repo.add(50, "oleg", "Старый текст")

        result = self.repo.update(50, "Новый <b>текст</b>")

        self.assertTrue(result)
        updated = self.repo.get_by_id(50)
        self.assertEqual(updated["message"], "Новый <b>текст</b>")
        self.assertEqual(updated["name"], "oleg")

    def test_update_nonexistent_id_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            self.repo.update(404, "Новое сообщение")

    def test_update_invalid_message_raises_errors(self) -> None:
        self.repo.add(51, "oleg", "Начальный текст")

        with self.assertRaises(ValueError):
            self.repo.update(51, "x" * 8097)

        with self.assertRaises(ValueError):
            self.repo.update(51, "")

        with self.assertRaises(TypeError):
            self.repo.update(51, 123)

    # --- Тесты для метода delete ---

    def test_delete_existing_comment_returns_true(self) -> None:
        self.repo.add(77, "dmitry", "Сообщение для удаления")

        deleted = self.repo.delete(77)

        self.assertTrue(deleted)
        self.assertIsNone(self.repo.get_by_id(77))

    def test_delete_nonexistent_comment_returns_false(self) -> None:
        self.assertFalse(self.repo.delete(9999))

    def test_delete_invalid_type_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            self.repo.delete("77")


if __name__ == "__main__":
    unittest.main()
