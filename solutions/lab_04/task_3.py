from collections import deque
from collections.abc import Iterable, Iterator
from typing import TypeVar
import tracemalloc

T = TypeVar('T')


def read_measurements(lines: Iterable[str]) -> Iterator[float]:
    """Parse nonblank lines."""
    for line in lines:
        if line.strip():
            yield float(line)


def filter_range(values: Iterable[float], minimum: float, maximum: float) -> Iterator[float]:
    """Keep values inside the closed interval."""
    for value in values:
        if minimum <= value <= maximum:
            yield value


def moving_average(values: Iterable[float], window_size: int) -> Iterator[float]:
    """Yield averages of full windows using bounded memory."""
    if window_size <= 0:
        raise ValueError('Размер окна должен быть положительным')
    window: deque[float] = deque()
    total = 0.0
    for value in values:
        if len(window) == window_size:
            total -= window.popleft()
        window.append(value)
        total += value
        if len(window) == window_size:
            yield total / window_size


def take(n: int, iterable: Iterable[T]) -> Iterator[T]:
    """Yield at most n items without reading an extra item."""
    iterator = iter(iterable)
    for _ in range(n):
        try:
            yield next(iterator)
        except StopIteration:
            return


def drop(n: int, iterable: Iterable[T]) -> Iterator[T]:
    """Skip the first n items."""
    iterator = iter(iterable)
    for _ in range(n):
        try:
            next(iterator)
        except StopIteration:
            return
    yield from iterator


def batch(iterable: Iterable[T], size: int) -> Iterator[list[T]]:
    """Yield batches, including the final incomplete batch."""
    if size <= 0:
        raise ValueError('Размер пакета должен быть положительным')
    current = []
    for value in iterable:
        current.append(value)
        if len(current) == size:
            yield current
            current = []
    if current:
        yield current


def pipeline(lines: Iterable[str]) -> Iterator[float]:
    """Compose three lazy processing stages."""
    return moving_average(filter_range(read_measurements(lines), 9, 15), 2)


def measure(lazy: bool) -> tuple[float, int]:
    """Measure peak traced allocation for equivalent computations."""
    tracemalloc.start()
    lines = (str(i % 20) for i in range(100_000))
    if lazy:
        result = sum(moving_average(filter_range(read_measurements(lines), 0, 19), 3))
    else:
        raw = list(lines)
        parsed = list(read_measurements(raw))
        filtered = list(filter_range(parsed, 0, 19))
        averages = list(moving_average(filtered, 3))
        result = sum(averages)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, peak


if __name__ == '__main__':
    raw_lines = ['10.0', '', '12.5', '100.0', '11.5', '13.0', '9.5']
    p = pipeline(raw_lines)
    print(next(p), next(p), list(p), list(p))
    print(list(pipeline(raw_lines)), raw_lines)
    print([x*x for x in range(1, 21) if x % 2 == 0])
    print({len(s) for s in raw_lines if s.strip()})
    print({x: x*x for x in range(1, 11)})
    print(sum(x*x for x in range(100_000)))
    print(list(batch(take(4, drop(1, pipeline(raw_lines))), 2)))
    try:
        next(moving_average([1], 0))
    except ValueError as error:
        print(error)
    for lazy in (True, False):
        print('lazy' if lazy else 'lists', measure(lazy))
