"""Задание 2. Повторно итерируемый диапазон с произвольным шагом."""


class StepRangeIterator:
    """Хранит независимое состояние одного обхода StepRange."""

    def __init__(self, start: int, stop: int, step: int) -> None:
        """Запоминает границу, шаг и следующее выдаваемое число."""
        if step == 0:
            raise ValueError("Шаг не должен быть равен нулю")
        self.current = start
        self.stop = stop
        self.step = step

    def __iter__(self) -> "StepRangeIterator":
        """Возвращает сам итератор без сброса состояния."""
        return self

    def __next__(self) -> int:
        """Выдаёт следующее число, не включая границу stop."""
        if (self.step > 0 and self.current >= self.stop) or (
            self.step < 0 and self.current <= self.stop
        ):
            raise StopIteration
        value = self.current
        self.current += self.step
        return value


class StepRange:
    """Представляет диапазон целых чисел, не сохраняя все его элементы."""

    def __init__(self, start: int, stop: int | None = None, step: int = 1) -> None:
        """Создаёт диапазон; при одном аргументе отсчёт начинается с нуля."""
        if stop is None:
            start, stop = 0, start
        if not all(isinstance(value, int) for value in (start, stop, step)):
            raise TypeError("Input values must be int")
        if step == 0:
            raise ValueError("Шаг не должен быть равен нулю")
        self.start = start
        self.stop = stop
        self.step = step

    def __iter__(self) -> StepRangeIterator:
        """Создаёт новый независимый итератор."""
        return StepRangeIterator(self.start, self.stop, self.step)

    def __len__(self) -> int:
        return max(0, (abs(self.stop - self.start) + abs(self.step) - 1) // abs(self.step))

    def __contains__(self, value: object) -> bool:
        """Проверяет границы и кратность смещения шагу без перебора."""
        if not isinstance(value, int):
            return False
        if self.step > 0:
            inside = self.start <= value < self.stop
        else:
            inside = self.stop < value <= self.start
        return inside and (value - self.start) % self.step == 0

    def __repr__(self) -> str:
        """Возвращает представление с аргументами конструктора."""
        return f"StepRange({self.start}, {self.stop}, {self.step})"


def main() -> None:
    """Проверяет диапазоны, протокол итератора и стоимость поиска."""
    for numbers, expected in (
        (StepRange(2, 11, 3), [2, 5, 8]),
        (StepRange(0, 5, 1), [0, 1, 2, 3, 4]),
        (StepRange(5, 0, -1), [5, 4, 3, 2, 1]),
        (StepRange(0, 0, 1), []),
        (StepRange(0, 5, -1), []),
        (StepRange(5, 0, 1), []),
        (StepRange(5), [0, 1, 2, 3, 4]),
    ):
        assert list(numbers) == expected
        assert list(numbers) == expected
        assert len(numbers) == len(expected)
        print(f"{numbers!r}: {list(numbers)}, len = {len(numbers)}")

    try:
        StepRange(1, 10, 0)
    except ValueError as error:
        print(f"Нулевой шаг: {error}")
    else:
        raise AssertionError("Нулевой шаг должен отклоняться")

    numbers = StepRange(2, 11, 3)
    first, second = iter(numbers), iter(numbers)
    assert first is not second
    assert iter(first) is first
    print("Вызов | Результат | Следующее first | Следующее second")
    for name, iterator, expected in (
        ("first", first, 2), ("second", second, 2),
        ("first", first, 5), ("second", second, 5),
        ("first", first, 8), ("second", second, 8),
    ):
        value = next(iterator)
        assert value == expected
        print(f"{name:6} | {value:9} | {first.current:15} | {second.current}")
    for iterator in (first, second):
        for _ in (1, 2):
            try:
                next(iterator)
            except StopIteration:
                pass
            else:
                raise AssertionError("Исчерпанный итератор должен завершаться")
    print("Оба итератора устойчиво возбуждают StopIteration")

    assert 5 in numbers and 6 not in numbers and 11 not in numbers
    assert 3 in StepRange(5, 0, -2)
    assert 0 not in StepRange(5, 0, -1)
    assert 0 not in StepRange(0, 5, -1)
    print(f"5 in {numbers!r}: {5 in numbers}; 6 in numbers: {6 in numbers}")

    large = StepRange(0, 1_000_000, 1)
    target = 999_999
    found = target in large
    comparisons = 0
    for value in large:
        comparisons += 1
        if value == target:
            break
    assert found and value == target and comparisons == 1_000_000
    print(f"Поиск {target}: __contains__ — O(1), перебор — {comparisons} сравнений")


if __name__ == "__main__":
    main()
