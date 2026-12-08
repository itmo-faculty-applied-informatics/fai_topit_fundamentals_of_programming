"""q9: новый вид события и ленивое представление."""
from collections.abc import Callable, Iterator
from datetime import datetime
from tasks.task_5 import CourseEvent, CourseJournal


class DeadlineEvent(CourseEvent):
    """Срок сдачи работы для указанного студента."""
    def __init__(self, student_id: str, laboratory_id: str, due_at: datetime,
                 created_at: datetime | None = None) -> None:
        super().__init__(created_at)
        self._student_id = student_id
        self.laboratory_id = laboratory_id
        self.due_at = due_at

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        return f"{self.student_id}: срок {self.laboratory_id} до {self.due_at.isoformat()}"


class FilteredJournalView:
    """Повторяемая ленивая выборка по предикату; хранит ссылку на исходный журнал."""
    def __init__(self, journal: CourseJournal,
                 predicate: Callable[[CourseEvent], bool]) -> None:
        self._journal = journal
        self._predicate = predicate

    def __iter__(self) -> Iterator[CourseEvent]:
        """Проверяйте предикат только при чтении; новые события видны в новом обходе."""
        for event in self._journal:
            if self._predicate(event):
                yield event
