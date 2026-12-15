from collections.abc import Iterable, Iterator
from typing import TypeVar

T = TypeVar('T')
U = TypeVar('U')


def consume(iterable):
    """Collect elements using the iteration protocol."""
    result = []
    iterator = iter(iterable)
    while True:
        try:
            result.append(next(iterator))
        except StopIteration:
            return result


def my_enumerate(iterable: Iterable[T], start: int = 0) -> Iterator[tuple[int, T]]:
    for value in iterable:
        yield start, value
        start += 1


def my_zip(first: Iterable[T], second: Iterable[U]) -> Iterator[tuple[T, U]]:
    a, b = iter(first), iter(second)
    while True:
        try:
            x, y = next(a), next(b)
        except StopIteration:
            return
        yield x, y


if __name__ == '__main__':
    from task_2 import StepRange
    values = [10, 20, 30]
    iterator = iter(values)
    print(iterator is values, iter(iterator) is iterator)
    print(next(iterator), next(iterator), next(iterator))
    try:
        next(iterator)
    except StopIteration as error:
        print(type(error).__name__)
    # next(iterator)
    partial = iter(values)
    next(partial)
    for source in (values, (1, 2), 'abc', range(3), partial):
        print(consume(source))
    print(consume(values), consume(values))
    print(consume(iterator), consume(iterator))
    for source in ([1, 2], 'ab', (x*x for x in range(3)), StepRange(2, 11, 3)):
        print(list(my_enumerate(source, 1)))
    for a, b in [([1, 2, 3], 'ab'), ('abc', (x for x in range(2))),
                 (StepRange(2, 11, 3), [1, 2, 3, 4])]:
        print(list(my_zip(a, b)))
