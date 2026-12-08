"""q3: ленивый конвейер и включения."""
from collections.abc import Iterable, Iterator
from collections import deque

def read_measurements(lines: Iterable[str]) -> Iterator[float]:
    """Пропустите пустые после strip строки; остальные преобразуйте float."""
    for line in lines:
        text = line.strip()
        if text:
            yield float(text)

def filter_range(values: Iterable[float], minimum: float, maximum: float) -> Iterator[float]:
    """Выдайте значения закрытого диапазона; проверьте границы."""
    if minimum > maximum:
        raise ValueError("Минимум не должен превышать максимум")
    for value in values:
        if minimum <= value <= maximum:
            yield value

def moving_average(values: Iterable[float], window_size: int) -> Iterator[float]:
    """Выдайте средние полных скользящих окон."""
    if window_size <= 0:
        raise ValueError("Размер окна должен быть положительным")
    window = deque(maxlen=window_size)
    for value in values:
        window.append(value)
        if len(window) == window_size:
            yield sum(window) / window_size

def measurement_pipeline(lines: Iterable[str], minimum: float, maximum: float, window_size: int) -> Iterator[float]:
    """Соедините три генератора, не читая источник."""
    numbers = read_measurements(lines)
    filtered = filter_range(numbers, minimum, maximum)
    return moving_average(filtered, window_size)

def even_squares(n: int) -> list[int]:
    """List comprehension: квадраты чётных чисел 1..n."""
    return [value * value for value in range(1, n + 1) if value % 2 == 0]

def nonempty_lengths(lines: Iterable[str]) -> set[int]:
    """Set comprehension: длины строк, кроме пустых."""
    return {len(line) for line in lines if line}

def square_table(n: int) -> dict[int, int]:
    """Dict comprehension: число и квадрат для 1..n."""
    return {value: value * value for value in range(1, n + 1)}

def sum_squares(n: int) -> int:
    """sum и генераторное выражение для квадратов 1..n."""
    return sum(value * value for value in range(1, n + 1))
