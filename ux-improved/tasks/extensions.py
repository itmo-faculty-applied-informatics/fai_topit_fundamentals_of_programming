"""q6: универсальные ленивые инструменты."""
from collections.abc import Callable, Iterable, Iterator
from typing import Any, TypeVar
T = TypeVar("T")
U = TypeVar("U")

def my_enumerate(iterable: Iterable[T], start: int = 0) -> Iterator[tuple[int, T]]:
    """Выдавайте пары номер/элемент."""
    index = start
    for value in iterable:
        yield index, value
        index += 1

def my_zip(*iterables: Iterable[Any]) -> Iterator[tuple[Any, ...]]:
    """Кортежи из любого числа источников; до исчерпания короткого."""
    if not iterables:
        return
    sources = [iter(source) for source in iterables]
    while True:
        row = []
        for source in sources:
            try:
                value = next(source)
            except StopIteration:
                return
            row.append(value)
        yield tuple(row)

def take(n: int, iterable: Iterable[T]) -> Iterator[T]:
    """Не более n элементов, без лишнего чтения."""
    if n < 0:
        raise ValueError("Количество не может быть отрицательным")
    if n == 0:
        return
    source = iter(iterable)
    remaining = n
    while remaining > 0:
        try:
            value = next(source)
        except StopIteration:
            return
        yield value
        remaining -= 1

def drop(n: int, iterable: Iterable[T]) -> Iterator[T]:
    """Пропустите n элементов и выдайте остальные."""
    if n < 0:
        raise ValueError("Количество не может быть отрицательным")
    source = iter(iterable)
    remaining = n
    while remaining > 0:
        try:
            next(source)
        except StopIteration:
            return
        remaining -= 1
    yield from source

def batch(iterable: Iterable[T], size: int) -> Iterator[list[T]]:
    """Списки размера size и последний неполный."""
    if size <= 0:
        raise ValueError("Размер порции должен быть положительным")
    group = []
    for value in iterable:
        group.append(value)
        if len(group) == size:
            yield group
            group = []
    if group:
        yield group


def my_map(function: Callable[..., U], *iterables: Iterable[Any]) -> Iterator[U]:
    """Применяйте function к очередному набору элементов; минимум один источник."""
    if not iterables:
        raise TypeError("Нужен хотя бы один источник")
    for values in my_zip(*iterables):
        yield function(*values)


def my_chain(*iterables: Iterable[T]) -> Iterator[T]:
    """Выдавайте все элементы первого источника, затем второго и так далее."""
    for source in iterables:
        yield from source
