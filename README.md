# Лабораторная работа №6: UI-тестирование с использованием Selenium и Page Object Model

Автоматизированные тесты для веб-приложения **Search Filter** (`https://www.globalsqa.com/angularJs-protractor/SearchFilter/`), построенные по паттерну **Page Object Model (POM)**.

## Структура проекта

```text
.
├── .gitignore
├── README.md
├── requirements.txt
├── pages/
│   ├── __init__.py
│   └── search_filter_page.py   # Page Object с локаторами и методами страницы
└── tests/
    ├── __init__.py
    └── test_search_filter.py   # Независимые UI-тесты на базе unittest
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

3. Запустите тесты:

```bash
python -m unittest discover -s tests -v
```
