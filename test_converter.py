import unittest

from converter import Converter


class TestConverter(unittest.TestCase):
    def test_upper_range_returns_1000(self):
        for x in (100.7, 100.8, 150.0, 1000.0):
            with self.subTest(x=x):
                self.assertEqual(Converter.do(x), 1000)

    def test_positive_range_returns_int_part(self):
        cases = [
            (0.1, 0),
            (0.9, 0),
            (1.0, 1),
            (65.7, 65),
            (99.9, 99),
            (100.0, 100),
            (100.6, 100),
        ]
        for x, expected in cases:
            with self.subTest(x=x):
                self.assertEqual(Converter.do(x), expected)

    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            Converter.do(0.0)

        # -0.0 == 0.0, поэтому должно быть исключение
        with self.assertRaises(ValueError):
            Converter.do(-0.0)

    def test_negative_range_returns_int_part_minus_5(self):
        cases = [
            (-0.1, -5),   # int(-0.1) = 0, 0 - 5 = -5
            (-0.9, -5),   # int(-0.9) = 0, 0 - 5 = -5
            (-1.0, -6),   # int(-1.0) = -1, -1 - 5 = -6
            (-15.7, -20), # int(-15.7) = -15, -15 - 5 = -20
            (-30.4, -35), # int(-30.4) = -30, -30 - 5 = -35
        ]
        for x, expected in cases:
            with self.subTest(x=x):
                self.assertEqual(Converter.do(x), expected)

    def test_lower_range_returns_minus_2000(self):
        for x in (-30.5, -30.6, -94.5, -2000.0):
            with self.subTest(x=x):
                self.assertEqual(Converter.do(x), -2000)

    def test_boundary_values(self):
        self.assertEqual(Converter.do(100.6), 100)
        self.assertEqual(Converter.do(100.7), 1000)
        self.assertEqual(Converter.do(-30.4), -35)
        self.assertEqual(Converter.do(-30.5), -2000)

    def test_unsupported_precision_raises_value_error(self):
        for x in (-30.45, -30.41, -30.49):
            with self.subTest(x=x):
                with self.assertRaises(ValueError):
                    Converter.do(x)



#   def test_returns_1000_for_100_7(self):
#       self.assertEqual(Converter.do(100.7), 1000)

#   def test_(self):
#       x = 65.7
#       expected = 65
#       result = Converter.do(x)
#       self.assertEqual(result, expected)

#if __name__ == "__main__":
#    unittest.main()


# coverage run -m unittest test_converter.py