from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import requests

from src.database import DatabaseRepository
from src.parser import ForumParser

FIXTURES_DIR = Path(__file__).parent / "fixtures"


class TestForumParser(unittest.TestCase):
    def setUp(self) -> None:
        self.parser = ForumParser()

    def _load_fixture(self, filename: str) -> str:
        return (FIXTURES_DIR / filename).read_text(encoding="utf-8")

    def test_parse_html_extracts_comments_from_fixture(self) -> None:
        html = self._load_fixture("forum_sample.html")

        comments = self.parser.parse_html(html)

        self.assertEqual(len(comments), 3)
        self.assertEqual(comments[0]["id"], 1001)
        self.assertEqual(comments[0]["name"], "alice")
        self.assertIn('<a href="https://example.com">здесь</a>', comments[0]["message"])

        self.assertEqual(comments[1]["id"], 1002)
        self.assertEqual(comments[1]["name"], "bob")
        self.assertIn("<code>python -m unittest</code>", comments[1]["message"])

        self.assertEqual(comments[2]["id"], 1003)
        self.assertEqual(comments[2]["name"], "alice")
        self.assertIn("<i>проверил</i>", comments[2]["message"])

    def test_parse_html_skips_deleted_and_invalid_comments(self) -> None:
        html = self._load_fixture("forum_edge_cases.html")

        comments = self.parser.parse_html(html)

        self.assertEqual(
            comments,
            [
                {
                    "id": 2001,
                    "name": "ivan",
                    "message": "Корректный комментарий",
                }
            ],
        )

    @patch("src.parser.requests.get")
    def test_parse_page_sends_user_agent_header_and_parses_response(self, mock_get: Mock) -> None:
        mock_response = Mock()
        mock_response.text = self._load_fixture("forum_sample.html")
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        url = "https://news.ycombinator.com/item?id=8863"
        comments = self.parser.parse_page(url)

        self.assertEqual(len(comments), 3)
        mock_get.assert_called_once()
        _, kwargs = mock_get.call_args
        self.assertIn("User-Agent", kwargs["headers"])
        self.assertTrue(kwargs["headers"]["User-Agent"])

    @patch("src.parser.requests.get")
    def test_parse_page_raises_http_error_on_bad_status(self, mock_get: Mock) -> None:
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_get.return_value = mock_response

        with self.assertRaises(requests.HTTPError):
            self.parser.parse_page("https://news.ycombinator.com/item?id=0")

    def test_save_to_db_inserts_parsed_comments_and_skips_duplicates(self) -> None:
        html = self._load_fixture("forum_sample.html")
        parsed_data = self.parser.parse_html(html)

        with DatabaseRepository(":memory:") as repo:
            first_saved = self.parser.save_to_db(parsed_data, repo)
            second_saved = self.parser.save_to_db(parsed_data, repo)

            self.assertEqual(first_saved, 3)
            self.assertEqual(second_saved, 0)
            self.assertEqual(len(repo.get_by_name("alice")), 2)
            self.assertEqual(repo.get_by_id(1002)["name"], "bob")


if __name__ == "__main__":
    unittest.main()
