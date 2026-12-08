"""q7–q8: воспроизводимые эксперименты; python -m tasks.experiments."""
from collections.abc import Callable, Iterable
import argparse
import tracemalloc
from tasks.task_2 import StepRange
from tasks.task_3 import measurement_pipeline


def membership_experiment(start: int, stop: int, step: int, value: int) -> dict:
    """Сравните value in StepRange и явный обход со счётчиком просмотренных чисел."""
    # Ключи: found (bool), visited (int), arithmetic_found (bool).
    # visited включает найденный элемент; при отсутствии равно длине диапазона.
    values = StepRange(start, stop, step)
    arithmetic_found = value in values
    found = False
    visited = 0
    for current in values:
        visited += 1
        if current == value:
            found = True
            break
    return {"found": found, "visited": visited, "arithmetic_found": arithmetic_found}


def eager_pipeline(lines: Iterable[str], minimum: float, maximum: float,
                   window_size: int) -> list[float]:
    """Списочный вариант: строки -> список чисел -> список фильтра -> список средних."""
    # Те же правила, что у measurement_pipeline; результат — список.
    if minimum > maximum:
        raise ValueError("Минимум не должен превышать максимум")
    if window_size <= 0:
        raise ValueError("Размер окна должен быть положительным")
    numbers = [float(line.strip()) for line in lines if line.strip()]
    filtered = [value for value in numbers if minimum <= value <= maximum]
    result = [sum(filtered[index:index + window_size]) / window_size
              for index in range(len(filtered) - window_size + 1)]
    return result


def measure_peak(action: Callable[[], float]) -> tuple[float, int]:
    """Готовый стенд: одно действие, его результат и пик выделений Python в байтах."""
    if tracemalloc.is_tracing():
        raise RuntimeError("Перед замером остановите уже работающий tracemalloc")
    tracemalloc.start()
    try:
        result = action()
        _, peak = tracemalloc.get_traced_memory()
        return result, peak
    finally:
        tracemalloc.stop()


def memory_experiment(n: int = 100_000, window_size: int = 10) -> dict:
    """Замерьте два конвейера на n строках str(i % 100), фильтр [0, 99]."""
    # Для каждого замера создайте НОВЫЙ генератор строк внутри action.
    # Потребите результат через sum, чтобы ленивый конвейер действительно работал.
    # measure_peak вызывается отдельно для каждого варианта.
    # Ключи: lazy_sum, eager_sum, lazy_peak, eager_peak.
    # n >= 0, window_size > 0; иначе ValueError.
    if n < 0:
        raise ValueError("Количество строк не может быть отрицательным")
    if window_size <= 0:
        raise ValueError("Размер окна должен быть положительным")

    def lazy_action() -> float:
        lines = (str(index % 100) for index in range(n))
        return sum(measurement_pipeline(lines, 0, 99, window_size))

    def eager_action() -> float:
        lines = (str(index % 100) for index in range(n))
        return sum(eager_pipeline(lines, 0, 99, window_size))

    lazy_sum, lazy_peak = measure_peak(lazy_action)
    eager_sum, eager_peak = measure_peak(eager_action)
    return {"lazy_sum": lazy_sum, "eager_sum": eager_sum,
            "lazy_peak": lazy_peak, "eager_peak": eager_peak}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=100_000)
    args = parser.parse_args()
    print("Принадлежность:", membership_experiment(0, 100_000, 3, 99_999))
    print("Память:", memory_experiment(args.n))


if __name__ == "__main__":
    main()
