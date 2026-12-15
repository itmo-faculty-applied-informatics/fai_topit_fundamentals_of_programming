from __future__ import annotations


class StepRangeIterator:
    """Independent cursor over an arithmetic progression."""

    def __init__(self, start: int, stop: int, step: int):
        self.current, self.stop, self.step = start, stop, step

    def __iter__(self) -> StepRangeIterator:
        return self

    def __next__(self) -> int:
        if (self.step > 0 and self.current >= self.stop or
                self.step < 0 and self.current <= self.stop):
            raise StopIteration
        value = self.current
        self.current += self.step
        return value

class StepRange:
    """Reusable integer progression without stored elements."""

    def __init__(self, start: int, stop: int, step: int = 1):
        if not all(isinstance(x, int) for x in (start, stop, step)):
            raise TypeError('Границы и шаг должны быть целыми')
        if step == 0:
            raise ValueError('Шаг не может быть нулевым')
        self.start, self.stop, self.step = start, stop, step

    def __iter__(self) -> StepRangeIterator:
        return StepRangeIterator(self.start, self.stop, self.step)

    def __len__(self) -> int:
        distance = self.stop - self.start if self.step > 0 else self.start - self.stop
        return max(0, (distance + abs(self.step) - 1) // abs(self.step))

    def __contains__(self, value: object) -> bool:
        if not isinstance(value, int):
            return False
        inside = self.start <= value < self.stop if self.step > 0 else self.stop < value <= self.start
        return inside and (value - self.start) % self.step == 0

    def __repr__(self) -> str:
        return f'StepRange({self.start}, {self.stop}, {self.step})'


if __name__ == '__main__':
    for r in (StepRange(0, 5), StepRange(5, 0, -1), StepRange(0, 0), StepRange(0, 5, -1)):
        print(r, list(r), len(r), list(r))
    r = StepRange(2, 11, 3)
    a, b = iter(r), iter(r)
    print('initial', a.current, b.current)
    for iterator in (a, a, b, a, b, b):
        print(next(iterator), 'state:', a.current, b.current)
    try:
        StepRange(0, 5, 0)
    except ValueError as error:
        print(error)
    large = StepRange(0, 1_000_000)
    print('contains:', 999_999 in large)
    count = 0
    for value in large:
        count += 1
        if value == 999_999:
            break
    print('linear comparisons:', count)
