from src.database import DatabaseRepository
from src.parser import ForumParser

DEMO_URL = "https://news.ycombinator.com/item?id=8863"


def main() -> None:
    parser = ForumParser()
    print(f"Загружаем комментарии со страницы: {DEMO_URL}")
    comments = parser.parse_page(DEMO_URL)
    print(f"Найдено комментариев: {len(comments)}")

    with DatabaseRepository("comments.db") as repo:
        added = parser.save_to_db(comments, repo)
        print(f"Сохранено новых записей в БД: {added}")

        if comments:
            first = repo.get_by_id(comments[0]["id"])
            print("Пример первой записи из БД:", first)


if __name__ == "__main__":
    main()
