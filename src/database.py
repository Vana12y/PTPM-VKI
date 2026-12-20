from __future__ import annotations

import sqlite3


class DatabaseRepository:
    """Репозиторий для хранения и управления комментариями форума в SQLite."""

    MAX_NAME_LENGTH = 256
    MAX_MESSAGE_LENGTH = 8096

    def __init__(self, db_path: str = ":memory:") -> None:
        if not isinstance(db_path, str) or not db_path.strip():
            raise ValueError("Путь к базе данных должен быть непустой строкой")

        self.db_path = db_path
        self.connection = sqlite3.connect(db_path)
        # Позволяет обращаться к столбцам результата по их именам
        self.connection.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self) -> None:
        """Создает таблицу comments, если она еще не существует."""
        with self.connection:
            self.connection.execute(
                f"""
                CREATE TABLE IF NOT EXISTS comments (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL CHECK(length(name) <= {self.MAX_NAME_LENGTH}),
                    message TEXT NOT NULL CHECK(length(message) <= {self.MAX_MESSAGE_LENGTH})
                )
                """
            )

    def _validate_comment_id(self, comment_id: int) -> None:
        """Проверяет, что идентификатор комментария является целым числом."""
        # В Python bool является подклассом int, поэтому отсекаем True/False отдельно
        if isinstance(comment_id, bool) or not isinstance(comment_id, int):
            raise TypeError("Поле 'id' должно быть целым числом (int)")

    def _validate_text(self, value: str, field_name: str, max_length: int) -> None:
        """Проверяет тип, непустое содержимое и допустимую длину строкового поля."""
        if not isinstance(value, str):
            raise TypeError(f"Поле '{field_name}' должно быть строкой (str)")
        if not value.strip():
            raise ValueError(f"Поле '{field_name}' не может быть пустым")
        if len(value) > max_length:
            raise ValueError(
                f"Длина поля '{field_name}' не должна превышать {max_length} символов "
                f"(передано: {len(value)})"
            )

    def get_by_id(self, comment_id: int) -> dict | None:
        """Возвращает один комментарий по ID в виде словаря или None, если запись не найдена."""
        self._validate_comment_id(comment_id)
        cursor = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE id = ?",
            (comment_id,),
        )
        row = cursor.fetchone()
        return dict(row) if row is not None else None

    def get_by_name(self, username: str) -> list[dict]:
        """Возвращает список всех комментариев пользователя с указанным логином."""
        if not isinstance(username, str):
            raise TypeError("Поле 'username' должно быть строкой (str)")

        cursor = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE name = ? ORDER BY id",
            (username,),
        )
        return [dict(row) for row in cursor.fetchall()]

    def add(self, comment_id: int, username: str, message: str) -> bool:
        """Добавляет новый комментарий после проверки типов и длины строк."""
        self._validate_comment_id(comment_id)
        self._validate_text(username, "name", self.MAX_NAME_LENGTH)
        self._validate_text(message, "message", self.MAX_MESSAGE_LENGTH)

        try:
            with self.connection:
                self.connection.execute(
                    "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
                    (comment_id, username, message),
                )
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"Комментарий с id={comment_id} уже существует") from exc

        return True

    def update(self, comment_id: int, new_message: str) -> bool:
        """Обновляет текст существующего комментария по его ID."""
        self._validate_comment_id(comment_id)
        self._validate_text(new_message, "message", self.MAX_MESSAGE_LENGTH)

        with self.connection:
            cursor = self.connection.execute(
                "UPDATE comments SET message = ? WHERE id = ?",
                (new_message, comment_id),
            )

        if cursor.rowcount == 0:
            raise ValueError(f"Комментарий с id={comment_id} не найден")

        return True

    def delete(self, comment_id: int) -> bool:
        """Удаляет комментарий по ID. Возвращает True, если запись была удалена."""
        self._validate_comment_id(comment_id)

        with self.connection:
            cursor = self.connection.execute(
                "DELETE FROM comments WHERE id = ?",
                (comment_id,),
            )

        return cursor.rowcount > 0

    def close(self) -> None:
        """Закрывает соединение с базой данных."""
        self.connection.close()

    def __enter__(self) -> "DatabaseRepository":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()
