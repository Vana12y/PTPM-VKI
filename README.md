# Лабораторная работа №5: Парсинг веб-страниц и юнит-тестирование (`unittest`)

Модульное решение на Python для сбора комментариев с веб-страниц форума (на примере Hacker News), сохранения их в SQLite и проверки работы через модульные тесты `unittest`.

## Структура проекта

```text
.
├── .gitignore
├── main.py                        # Пример запуска парсера и сохранения в БД
├── README.md
├── requirements.txt
├── src/
│   ├── __init__.py
│   ├── database.py                # Класс DatabaseRepository (SQLite CRUD + валидация)
│   └── parser.py                  # Класс ForumParser (requests + BeautifulSoup)
└── tests/
    ├── __init__.py
    ├── fixtures/
    │   ├── forum_sample.html      # HTML-слепок с примерами комментариев
    │   └── forum_edge_cases.html  # HTML-слепок с крайними случаями
    ├── test_database.py           # Юнит-тесты для DatabaseRepository
    └── test_parser.py             # Юнит-тесты для ForumParser
```

## Установка и запуск

1. Создайте и активируйте виртуальное окружение:

```bash
python -m venv venv
venv\Scripts\activate
```

2. Установите зависимости:

```bash
pip install -r requirements.txt
```

3. Запустите все тесты:

```bash
python -m unittest discover -s tests -v
```

4. Пример запуска парсера на реальной странице:

```bash
python main.py
```
