from abc import ABC, abstractmethod
from collections import Counter
from collections.abc import Callable, Iterable, Iterator
from datetime import datetime
from task_4 import Course, Student, Submission


class CourseEvent(ABC):
    """Common interface and creation time of a course event."""

    def __init__(self, student_id: str):
        if not Student.valid_id(student_id):
            raise ValueError('Некорректный идентификатор')
        self._student_id = student_id
        self.created_at = datetime.now()

    @property
    @abstractmethod
    def student_id(self) -> str:
        return self._student_id

    @abstractmethod
    def describe(self) -> str:
        """Return a human-readable event description."""


class StudentEvent(CourseEvent):
    """Shared implementation of the student identifier property."""

    @property
    def student_id(self) -> str:
        return self._student_id
    def describe(self) -> str: return None


class SubmissionEvent(StudentEvent):
    """An attempt submission event."""

    def __init__(self, submission: Submission):
        super().__init__(submission.student_id)
        self.submission = submission

    def describe(self) -> str:
        s = self.submission
        return f'{s.student_id}: {s.laboratory_id}, попытка {s.attempt}, балл {s.score}'


class AttendanceEvent(StudentEvent):
    """Attendance at a lesson."""

    def __init__(self, student_id: str, lesson: str):
        super().__init__(student_id)
        self.lesson = lesson

    def describe(self) -> str:
        return f'{self.student_id}: посещение {self.lesson}'


class CommentEvent(StudentEvent):
    """Feedback event."""

    def __init__(self, student_id: str, comment: str):
        super().__init__(student_id)
        self.comment = comment

    def describe(self) -> str:
        return f'{self.student_id}: комментарий {self.comment}'


class DeadlineEvent(StudentEvent):
    """Notification about a lab deadline."""

    def __init__(self, student_id: str, laboratory_id: str, deadline: str):
        super().__init__(student_id)
        self.laboratory_id, self.deadline = laboratory_id, deadline

    def describe(self) -> str:
        return f'{self.student_id}: срок {self.laboratory_id} — {self.deadline}'


class CourseJournal:
    """Ordered collection of course events."""

    def __init__(self):
        self._events: list[CourseEvent] = []

    def add(self, event: CourseEvent) -> None:
        """Append an event."""
        if not isinstance(event, CourseEvent):
            raise TypeError('Ожидается CourseEvent')
        self._events.append(event)

    def __len__(self) -> int:
        return len(self._events)

    def __iter__(self) -> Iterator[CourseEvent]:
        return iter(self._events)

    def __getitem__(self, index: int | slice) -> CourseEvent | list[CourseEvent]:
        return self._events[index]

    def __str__(self) -> str:
        return f'Журнал: {len(self)} событий'

    def __repr__(self) -> str:
        return f'CourseJournal(count={len(self)}, summary={self.summary()!r})'

    def events_for_student(self, student_id: str) -> Iterator[CourseEvent]:
        """Yield events for one student."""
        for event in self:
            if event.student_id == student_id:
                yield event

    def events_by_type(self, event_type: type[CourseEvent]) -> Iterator[CourseEvent]:
        """Yield events of a given class (including subclasses)."""
        for event in self:
            if isinstance(event, event_type):
                yield event

    def summary(self) -> dict[str, int]:
        """Count events by class name."""
        return dict(Counter(type(event).__name__ for event in self))


def render_timeline(events: Iterable[CourseEvent]) -> str:
    """Render events in input order via polymorphism."""
    return '\n'.join(f'{e.created_at:%H:%M:%S} {e.describe()}' for e in events)


class ScoreView:
    """Reusable lazy view of submission scores."""

    def __init__(self, journal: CourseJournal):
        self.journal = journal

    def __iter__(self) -> Iterator[float]:
        for event in self.journal.events_by_type(SubmissionEvent):
            yield event.submission.score


class FilteredJournalView:
    """Reusable lazy view using a predicate."""

    def __init__(self, journal: CourseJournal, predicate: Callable[[CourseEvent], bool]):
        self.journal, self.predicate = journal, predicate

    def __iter__(self) -> Iterator[CourseEvent]:
        for event in self.journal:
            if self.predicate(event):
                yield event


def is_attendance(event: CourseEvent) -> bool:
    """Select attendance events."""
    return isinstance(event, AttendanceEvent)


if __name__ == '__main__':
    course, journal = Course(), CourseJournal()
    for ident, name in [('s1', 'Анна'), ('s2', 'Иван'), ('s3', 'Ольга')]:
        course.add_student(Student(ident, name))
        journal.add(AttendanceEvent(ident, 'Python'))
        journal.add(CommentEvent(ident, 'Обратная связь'))
    for s in [Submission('s1', 'lab1', 1, 60), Submission('s1', 'lab1', 2, 90),
              Submission('s2', 'lab1', 1, 80), Submission('s3', 'lab1', 1, 70)]:
        course.submit(s)
        journal.add(SubmissionEvent(s))
    journal.add(DeadlineEvent('s1', 'lab2', '2026-12-15'))
    print(journal, repr(journal), len(journal))
    print(render_timeline(journal))
    print(render_timeline(journal.events_for_student('s1')))
    print(render_timeline(journal.events_by_type(SubmissionEvent)))
    print(render_timeline(journal[:3]))
    scores = ScoreView(journal)
    print('scores:', list(scores), 'mean:', sum(scores)/len(list(scores)), 'max:', max(scores))
    view = FilteredJournalView(journal, is_attendance)
    print(render_timeline(view), render_timeline(view), sep='\n')
    print(render_timeline(FilteredJournalView(journal, lambda e: e.student_id == 's2')))
