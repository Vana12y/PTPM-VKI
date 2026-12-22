import unittest

from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from pages.search_filter_page import SearchFilterPage


class TestSearchFilter(unittest.TestCase):
    """Автоматизированные UI-тесты для Search Filter (Page Object Model)."""

    def setUp(self) -> None:
        options = Options()
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        self.driver = webdriver.Chrome(options=options)
        self.page = SearchFilterPage(self.driver).open()

    def tearDown(self) -> None:
        self.driver.quit()

    def test_initial_table_shows_all_five_transactions(self) -> None:
        self.assertEqual(self.page.get_rows_count(), 5)

    def test_filter_by_payee_name(self) -> None:
        self.page.enter_payee("HouseRent")
        results = self.page.get_results()

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["payee"], "HouseRent")
        self.assertEqual(results[0]["amount"], "1000")

    def test_filter_by_account(self) -> None:
        self.page.select_account("Bank Savings")
        results = self.page.get_results()

        self.assertEqual(len(results), 2)
        for item in results:
            self.assertEqual(item["account"], "Bank Savings")

    def test_filter_by_type_income(self) -> None:
        self.page.select_type("INCOME")
        results = self.page.get_results()

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["payee"], "Salary")
        self.assertEqual(results[0]["type"], "INCOME")

    def test_combined_filter_account_and_type(self) -> None:
        self.page.select_account("Bank Savings")
        self.page.select_type("EXPENDITURE")
        results = self.page.get_results()

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["payee"], "InternetBill")

    def test_filter_by_expenditure_payees_ignores_income(self) -> None:
        self.page.enter_expenditure_payee("Salary")
        self.assertEqual(self.page.get_rows_count(), 0)

        self.page.enter_expenditure_payee("Power")
        results = self.page.get_results()
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["payee"], "PowerBill")

    def test_reset_filters_restores_all_rows(self) -> None:
        self.page.enter_payee("PowerBill")
        self.page.select_account("Cash")
        self.assertEqual(self.page.get_rows_count(), 1)

        self.page.reset_filters()
        self.assertEqual(self.page.get_rows_count(), 5)

    def test_empty_search_result_when_no_matches(self) -> None:
        self.page.enter_payee("UnknownPayee123")
        self.assertEqual(self.page.get_rows_count(), 0)
        self.assertEqual(self.page.get_results(), [])


if __name__ == "__main__":
    unittest.main()
