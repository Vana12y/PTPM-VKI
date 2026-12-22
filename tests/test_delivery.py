import unittest

from Delivery import calculate_delivery_cost


class TestDelivery(unittest.TestCase):
    """Юнит-тесты для модуля расчета доставки Delivery.py."""

    # --- Базовые и граничные сценарии ---

    def test_minimum_allowed_weight_and_distance(self):
        cost, date_str = calculate_delivery_cost(0.1, 1, "обычный")
        # 200 + 1 * 5 = 205 руб., срок минимум 1 день -> 2026-09-04
        self.assertEqual(cost, 205)
        self.assertEqual(date_str, "2026-09-04")

    def test_standard_parcel_500_km(self):
        cost, date_str = calculate_delivery_cost(2.0, 500, "обычный")
        # 200 + 500 * 5 = 2700 руб., 500 // 500 = 1 день -> 2026-09-04
        self.assertEqual(cost, 2700)
        self.assertEqual(date_str, "2026-09-04")

    def test_medium_weight_multiplier_applies(self):
        cost, _ = calculate_delivery_cost(10.0, 100, "обычный")
        # (200 + 500) * 1.2 = 840 руб.
        self.assertEqual(cost, 840)

    def test_heavy_weight_boundary_20_kg(self):
        cost, _ = calculate_delivery_cost(20.0, 100, "обычный")
        # (200 + 500) * 1.5 = 1050 руб.
        self.assertEqual(cost, 1050)

    def test_fragile_package_surcharge(self):
        cost, _ = calculate_delivery_cost(2.0, 100, "хрупкий")
        # 200 + 500 + 300 = 1000 руб.
        self.assertEqual(cost, 1000)

    def test_dangerous_package_surcharge(self):
        cost, _ = calculate_delivery_cost(2.0, 100, "опасный")
        # 200 + 500 + 1000 = 1700 руб.
        self.assertEqual(cost, 1700)

    def test_weight_out_of_range_returns_error(self):
        self.assertEqual(calculate_delivery_cost(0.05, 100, "обычный"), (-1, "0000-00-00"))
        self.assertEqual(calculate_delivery_cost(50.1, 100, "обычный"), (-1, "0000-00-00"))

    def test_distance_out_of_range_returns_error(self):
        self.assertEqual(calculate_delivery_cost(2.0, 0, "обычный"), (-1, "0000-00-00"))
        self.assertEqual(calculate_delivery_cost(2.0, 5001, "обычный"), (-1, "0000-00-00"))

    def test_unknown_package_type_returns_error(self):
        self.assertEqual(calculate_delivery_cost(2.0, 100, "жидкий"), (-1, "0000-00-00"))

    def test_maximum_allowed_weight_and_distance(self):
        cost, date_str = calculate_delivery_cost(50.0, 5000, "обычный")
        # (200 + 25000) * 1.5 = 37800 руб., 5000 // 500 = 10 дней -> 2026-09-13
        self.assertEqual(cost, 37800)
        self.assertEqual(date_str, "2026-09-13")

    # --- Тесты, выявляющие дефекты в логике Delivery.py ---

    def test_express_cost_should_not_be_cheaper_than_standard(self):
        standard_cost, _ = calculate_delivery_cost(2.0, 100, "обычный", is_express=False)
        express_cost, _ = calculate_delivery_cost(2.0, 100, "обычный", is_express=True)
        # Срочная доставка должна стоить дороже обычной, а не в 2 раза дешевле
        self.assertGreater(express_cost, standard_cost)

    def test_express_delivery_minimum_one_day(self):
        _, date_str = calculate_delivery_cost(2.0, 100, "обычный", is_express=True)
        # При сроке 1 день экспресс-доставка не может приехать в день отправки (2026-09-03)
        self.assertNotEqual(date_str, "2026-09-03")

    def test_weight_boundary_five_kg_uses_multiplier(self):
        cost, _ = calculate_delivery_cost(5.0, 100, "обычный")
        # На границе 5.0 кг ожидается коэффициент 1.2: (200 + 500) * 1.2 = 840
        self.assertEqual(cost, 840)

    def test_distance_999_rounds_days_up(self):
        _, date_str = calculate_delivery_cost(2.0, 999, "обычный")
        # 999 км > 500 км, поэтому доставка должна занимать 2 дня (2026-09-05), а не 1
        self.assertEqual(date_str, "2026-09-05")

    def test_non_numeric_weight_returns_error_safely(self):
        result = calculate_delivery_cost("10", 100, "обычный")
        self.assertEqual(result, (-1, "0000-00-00"))


if __name__ == "__main__":
    unittest.main()
