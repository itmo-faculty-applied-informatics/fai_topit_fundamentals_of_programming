"""q1: ручной протокол итерации."""
from collections.abc import Iterable
from typing import TypeVar
T = TypeVar("T")

def consume(iterable: Iterable[T]) -> list[T]:
    """Соберите оставшиеся элементы через iter, next, while и StopIteration."""
    source = iter(iterable)
    result = []
    while True:
        try:
            value = next(source)
        except StopIteration:
            return result
        result.append(value)
