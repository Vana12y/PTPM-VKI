from __future__ import annotations

import requests
from bs4 import BeautifulSoup, Tag

from src.database import DatabaseRepository


class ForumParser:
    """Парсер комментариев с веб-страниц форумов (на примере Hacker News)."""

    DEFAULT_HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }

    def __init__(self, headers: dict[str, str] | None = None, timeout: int = 10) -> None:
        self.headers = dict(self.DEFAULT_HEADERS)
        if headers:
            self.headers.update(headers)

        # Гарантируем наличие User-Agent даже если передан словарь без него
        if "User-Agent" not in self.headers or not self.headers["User-Agent"].strip():
            self.headers["User-Agent"] = self.DEFAULT_HEADERS["User-Agent"]

        self.timeout = timeout

    def parse_page(self, url: str) -> list[dict]:
        """Скачивает HTML-страницу по URL и возвращает список найденных комментариев."""
        if not isinstance(url, str) or not url.strip():
            raise ValueError("URL страницы должен быть непустой строкой")

        response = requests.get(url, headers=self.headers, timeout=self.timeout)
        response.raise_for_status()
        return self.parse_html(response.text)

    def parse_html(self, html: str) -> list[dict]:
        """Извлекает ID, логин автора и текст комментария из готового HTML-кода."""
        if not isinstance(html, str):
            raise TypeError("HTML-код должен быть строкой (str)")

        soup = BeautifulSoup(html, "lxml")
        comments = []

        for row in soup.select("tr.athing.comtr"):
            parsed = self._parse_comment_row(row)
            if parsed is not None:
                comments.append(parsed)

        return comments

    def _parse_comment_row(self, row: Tag) -> dict | None:
        """Разбирает один блок комментария. Возвращает None, если данные неполные."""
        raw_id = row.get("id")
        if raw_id is None or not str(raw_id).isdigit():
            return None

        author_tag = row.select_one("a.hnuser, span.comhead a[href^='user?id=']")
        message_tag = row.select_one("div.commtext")
        if author_tag is None or message_tag is None:
            return None

        username = author_tag.get_text(strip=True)
        message_html = message_tag.decode_contents().strip()
        if not username or not message_html:
            return None

        return {
            "id": int(raw_id),
            "name": username,
            "message": message_html,
        }

    def save_to_db(self, parsed_data: list[dict], repository: DatabaseRepository) -> int:
        """Сохраняет собранные комментарии в БД через DatabaseRepository.

        Пропускает комментарии, которые уже есть в базе.
        Возвращает количество новых добавленных записей.
        """
        if not isinstance(repository, DatabaseRepository):
            raise TypeError("Параметр repository должен быть экземпляром DatabaseRepository")

        saved_count = 0
        for item in parsed_data:
            comment_id = item["id"]
            username = item["name"]
            message = item["message"]

            if repository.get_by_id(comment_id) is None:
                repository.add(comment_id, username, message)
                saved_count += 1

        return saved_count
