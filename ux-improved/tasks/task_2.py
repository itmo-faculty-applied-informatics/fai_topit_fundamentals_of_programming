"""q2: повторяемый диапазон и отдельное состояние обхода."""
from __future__ import annotations

class StepRange:
    """Диапазон целых чисел, не хранящий все значения."""
    def __init__(self, start: int, stop: int, step: int = 1) -> None:
        """Сохраните параметры; нулевой шаг запрещён."""
        if step == 0:
            raise ValueError("Шаг не может быть нулевым")
        self.start = start
        self.stop = stop
        self.step = step

    def __iter__(self) -> StepRangeIterator:
        """Создайте новый независимый итератор."""
        return StepRangeIterator(self.start, self.stop, self.step)

    def __len__(self) -> int:
        """Число шагов до исключённой правой границы, без обхода."""
        distance = self.stop - self.start if self.step > 0 else self.start - self.stop
        stride = abs(self.step)
        return max(0, (distance + stride - 1) // stride)

    def __contains__(self, value: object) -> bool:
        """Проверка границ и кратности смещения шагу."""
        if type(value) is not int:
            return False
        if self.step > 0:
            inside = self.start <= value < self.stop
        else:
            inside = self.stop < value <= self.start
        return inside and (value - self.start) % self.step == 0

    def __repr__(self) -> str:
        return f"StepRange({self.start}, {self.stop}, {self.step})"


class StepRangeIterator:
    """Одноразовый обход диапазона."""
    def __init__(self, start: int, stop: int, step: int) -> None:
        """Сохраните текущее число, границу и шаг."""
        self.current = start
        self.stop = stop
        self.step = step

    def __iter__(self) -> StepRangeIterator:
        """Верните сам итератор."""
        return self

    def __next__(self) -> int:
        """Верните очередное число или возбудите StopIteration."""
        if ((self.step > 0 and self.current >= self.stop)
                or (self.step < 0 and self.current <= self.stop)):
            raise StopIteration
        value = self.current
        self.current += self.step
        return value
