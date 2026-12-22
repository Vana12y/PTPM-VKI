from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


class SearchFilterPage:
    """Page Object для страницы фильтрации транзакций Search Filter."""

    URL = "https://www.globalsqa.com/angularJs-protractor/SearchFilter/"

    # Защищенные локаторы элементов страницы
    _PAYEE_INPUT = (By.ID, "input1")
    _ACCOUNT_SELECT = (By.ID, "input2")
    _TYPE_SELECT = (By.ID, "input3")
    _EXPENDITURE_PAYEE_INPUT = (By.ID, "input4")
    _TABLE_BODY = (By.CSS_SELECTOR, "table tbody")
    _TABLE_ROWS = (By.CSS_SELECTOR, "table tbody tr")

    def __init__(self, driver: WebDriver, timeout: int = 10) -> None:
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open(self) -> "SearchFilterPage":
        """Открывает страницу и дожидается инициализации таблицы AngularJS."""
        self.driver.get(self.URL)
        self.wait.until(EC.presence_of_element_located(self._PAYEE_INPUT))
        self.wait.until(lambda d: len(d.find_elements(*self._TABLE_ROWS)) > 0)
        return self

    def enter_payee(self, payee_name: str) -> None:
        """Вводит текст в поле поиска по Payee."""
        field = self.wait.until(EC.visibility_of_element_located(self._PAYEE_INPUT))
        field.clear()
        if payee_name:
            field.send_keys(payee_name)

    def select_account(self, account_name: str) -> None:
        """Выбирает счет в выпадающем списке Search By Account."""
        select_element = self.wait.until(EC.element_to_be_clickable(self._ACCOUNT_SELECT))
        Select(select_element).select_by_visible_text(account_name)

    def select_type(self, txn_type: str) -> None:
        """Выбирает тип операции в выпадающем списке Search By Type."""
        select_element = self.wait.until(EC.element_to_be_clickable(self._TYPE_SELECT))
        Select(select_element).select_by_visible_text(txn_type)

    def enter_expenditure_payee(self, payee_name: str) -> None:
        """Вводит текст в поле поиска по расходам (Search by Expenditure Payees)."""
        field = self.wait.until(EC.visibility_of_element_located(self._EXPENDITURE_PAYEE_INPUT))
        field.clear()
        if payee_name:
            field.send_keys(payee_name)

    def reset_filters(self) -> None:
        """Сбрасывает все поля и выпадающие списки к значениям по умолчанию."""
        self.enter_payee("")
        self.select_account("All Accounts")
        self.select_type("All Types")
        self.enter_expenditure_payee("")

    def get_rows_count(self) -> int:
        """Возвращает количество строк, отображаемых в таблице результатов."""
        self.wait.until(EC.presence_of_element_located(self._TABLE_BODY))
        return len(self.driver.find_elements(*self._TABLE_ROWS))

    def get_results(self) -> list[dict[str, str]]:
        """Возвращает список словарей с данными найденных строк таблицы."""
        self.wait.until(EC.presence_of_element_located(self._TABLE_BODY))
        rows = self.driver.find_elements(*self._TABLE_ROWS)
        results = []

        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) >= 5:
                results.append(
                    {
                        "index": cells[0].text.strip(),
                        "account": cells[1].text.strip(),
                        "type": cells[2].text.strip(),
                        "payee": cells[3].text.strip(),
                        "amount": cells[4].text.strip(),
                    }
                )

        return results
