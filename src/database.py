import sqlite3


class RegistrationDatabase:
    """Класс для работы с базой данных SQLite (история проверок регистрации)."""

    def __init__(self, db_path: str = ":memory:") -> None:
        self.db_path = db_path
        self.connection = sqlite3.connect(db_path)
        self.connection.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self) -> None:
        with self.connection:
            self.connection.execute(
                """
                CREATE TABLE IF NOT EXISTS registrations (
                    login TEXT NOT NULL,
                    password TEXT NOT NULL,
                    password_confirm TEXT NOT NULL,
                    auth_result INTEGER NOT NULL,
                    error_message TEXT NOT NULL,
                    PRIMARY KEY (login, password, password_confirm)
                )
                """
            )

    def add_record(
        self,
        login: str,
        password: str,
        password_confirm: str,
        auth_result: bool,
        error_message: str,
    ) -> None:
        """Добавляет запись о проверке регистрации в БД."""
        with self.connection:
            self.connection.execute(
                """
                INSERT INTO registrations (
                    login, password, password_confirm, auth_result, error_message
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (login, password, password_confirm, int(auth_result), error_message),
            )

    def get_record(self, login: str, password: str, password_confirm: str) -> dict | None:
        """Возвращает запись по логину, паролю и подтверждению или None."""
        cursor = self.connection.execute(
            """
            SELECT login, password, password_confirm, auth_result, error_message
            FROM registrations
            WHERE login = ? AND password = ? AND password_confirm = ?
            """,
            (login, password, password_confirm),
        )
        row = cursor.fetchone()
        if row is None:
            return None

        return {
            "login": row["login"],
            "password": row["password"],
            "password_confirm": row["password_confirm"],
            "auth_result": bool(row["auth_result"]),
            "error_message": row["error_message"],
        }

    def delete_record(self, login: str, password: str, password_confirm: str) -> bool:
        """Удаляет запись из БД. Возвращает True, если строка была удалена."""
        with self.connection:
            cursor = self.connection.execute(
                """
                DELETE FROM registrations
                WHERE login = ? AND password = ? AND password_confirm = ?
                """,
                (login, password, password_confirm),
            )
        return cursor.rowcount > 0

    def close(self) -> None:
        self.connection.close()

    def __enter__(self) -> "RegistrationDatabase":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()
