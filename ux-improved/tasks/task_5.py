"""q5: наследование, полиморфизм и представление журнала."""
from __future__ import annotations
from abc import ABC, abstractmethod
from collections.abc import Iterable, Iterator
from datetime import datetime
from tasks.task_4 import Submission


class CourseEvent(ABC):
    """Готовый общий интерфейс события."""
    def __init__(self, created_at: datetime | None = None) -> None:
        self.created_at = created_at if created_at is not None else datetime.now()

    @property
    @abstractmethod
    def student_id(self) -> str:
        """ID студента, к которому относится событие."""
        raise NotImplementedError

    @abstractmethod
    def describe(self) -> str:
        """Текст события без даты."""
        raise NotImplementedError


class SubmissionEvent(CourseEvent):
    """Событие сдачи хранит исходную неизменяемую запись."""
    def __init__(self, submission: Submission, created_at: datetime | None = None) -> None:
        super().__init__(created_at)
        self.submission = submission

    @property
    def student_id(self) -> str:
        return self.submission.student_id

    def describe(self) -> str:
        return (f"{self.student_id}: {self.submission.laboratory_id}, "
                f"попытка {self.submission.attempt}, балл {self.submission.score:g}")


class AttendanceEvent(CourseEvent):
    """Посещение занятия."""
    def __init__(self, student_id: str, lesson: str,
                 created_at: datetime | None = None) -> None:
        super().__init__(created_at)
        self._student_id = student_id
        self.lesson = lesson

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        return f"{self.student_id}: посещение {self.lesson}"


class CommentEvent(CourseEvent):
    """Текстовый комментарий студенту."""
    def __init__(self, student_id: str, text: str,
                 created_at: datetime | None = None) -> None:
        super().__init__(created_at)
        self._student_id = student_id
        self.text = text

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        return f"{self.student_id}: комментарий {self.text}"


class CourseJournal:
    """События в порядке добавления."""
    def __init__(self) -> None:
        self._events: list[CourseEvent] = []

    def add(self, event: CourseEvent) -> None:
        """Добавьте событие."""
        self._events.append(event)

    def __len__(self) -> int:
        """Количество событий."""
        return len(self._events)

    def __iter__(self) -> Iterator[CourseEvent]:
        """Независимый обход событий."""
        return iter(self._events)

    def __getitem__(self, index: int | slice) -> CourseEvent | list[CourseEvent]:
        """Индекс или срез как у списка."""
        return self._events[index]

    def events_for_student(self, student_id: str) -> Iterator[CourseEvent]:
        """Генератор событий студента."""
        for event in self._events:
            if event.student_id == student_id:
                yield event

    def events_by_type(self, event_type: type[CourseEvent]) -> Iterator[CourseEvent]:
        """Генератор событий указанного типа и его подклассов."""
        for event in self._events:
            if isinstance(event, event_type):
                yield event

    def summary(self) -> dict[str, int]:
        """Новый словарь количества событий по именам классов."""
        counts: dict[str, int] = {}
        for event in self._events:
            name = type(event).__name__
            counts[name] = counts.get(name, 0) + 1
        return counts

    def __str__(self) -> str:
        """Формат CourseJournal(events=N)."""
        return f"CourseJournal(events={len(self)})"

    def __repr__(self) -> str:
        """Формат CourseJournal(events=N)."""
        return str(self)


def render_timeline(events: Iterable[CourseEvent]) -> str:
    """Соедините дату и describe каждого события через перевод строки."""
    return "\n".join(f"{event.created_at.isoformat()} | {event.describe()}" for event in events)


class ScoreView:
    """Повторяемый ленивый обход баллов текущего журнала."""
    def __init__(self, journal: CourseJournal) -> None:
        self._journal = journal

    def __iter__(self) -> Iterator[float]:
        """Выдавайте score событий SubmissionEvent."""
        for event in self._journal:
            if isinstance(event, SubmissionEvent):
                yield event.submission.score
