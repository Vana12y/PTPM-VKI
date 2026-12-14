class Converter:
    @staticmethod
    def do(x: float) -> int:
        if x >= 100.7:
            return 1000

        if x > 0:
            return int(x)

        if x == 0.0:
            raise ValueError("Значение x не может быть равно 0.0")

        if x >= -30.4:
            return int(x) - 5

        if x <= -30.5:
            return -2000

        # На случай значения вне заявленной точности 1 знак после запятой
        raise ValueError("Неподдерживаемое значение: ожидается число с точностью 1 знак после запятой")