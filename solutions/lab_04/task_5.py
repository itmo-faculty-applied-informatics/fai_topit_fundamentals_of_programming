from abc import ABC, abstractmethod
from datetime import datetime
from typing import Callable, Iterable, Optional

from task_4 import Submission


class CourseEvent(ABC):
    """Абстрактное базовое событие учебного курса."""

    def __init__(self, created_at: Optional[datetime] = None):
        """Сохраняет время создания события."""
        if created_at is None:
            created_at = datetime.now()

        self.created_at = created_at

    @property
    @abstractmethod
    def student_id(self) -> str:
        """Идентификатор студента, к которому относится событие."""
        raise NotImplementedError

    @abstractmethod
    def describe(self) -> str:
        """Возвращает текстовое описание события."""
        raise NotImplementedError


class SubmissionEvent(CourseEvent):
    """Событие сдачи лабораторной работы."""

    def __init__(self, submission: Submission,
                 created_at: Optional[datetime] = None):
        """Связывает событие с объектом Submission."""
        super().__init__(created_at)
        self.submission = submission

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор автора работы."""
        return self.submission.student_id

    def describe(self) -> str:
        """Формирует описание сдачи лабораторной."""
        return (
            f"Студент {self.student_id} сдал {self.submission.laboratory_id}, "
            f"попытка {self.submission.attempt}, "
            f"результат {self.submission.score:.1f}"
        )


class AttendanceEvent(CourseEvent):
    """Событие посещения занятия."""

    def __init__(self, student_id: str, lesson: str, attended: bool = True,
                 created_at: Optional[datetime] = None):
        """Сохраняет студента, занятие и отметку о посещении."""
        super().__init__(created_at)
        self.__student_id = student_id
        self.lesson = lesson
        self.attended = attended

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор студента."""
        return self.__student_id

    def describe(self) -> str:
        """Формирует описание посещения."""
        status = "посетил" if self.attended else "пропустил"
        return f"Студент {self.student_id} {status} занятие «{self.lesson}»"


class CommentEvent(CourseEvent):
    """Событие текстовой обратной связи."""

    def __init__(self, student_id: str, text: str,
                 created_at: Optional[datetime] = None):
        """Сохраняет автора обратной связи и ее текст."""
        super().__init__(created_at)
        self.__student_id = student_id
        self.text = text

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор студента."""
        return self.__student_id

    def describe(self) -> str:
        """Формирует описание комментария."""
        return f"Комментарий студенту {self.student_id}: {self.text}"


class DeadlineEvent(CourseEvent):
    """Событие, сообщающее о сроке сдачи работы."""

    def __init__(self, student_id: str, laboratory_id: str, deadline: str,
                 created_at: Optional[datetime] = None):
        """Сохраняет студента, лабораторную и срок сдачи."""
        super().__init__(created_at)
        self.__student_id = student_id
        self.laboratory_id = laboratory_id
        self.deadline = deadline

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор студента."""
        return self.__student_id

    def describe(self) -> str:
        """Формирует описание срока сдачи."""
        return (
            f"Для студента {self.student_id} установлен срок "
            f"сдачи {self.laboratory_id}: {self.deadline}"
        )


class CourseJournal:
    """Журнал событий, сохраняющий порядок их добавления."""

    def __init__(self):
        """Создает пустой журнал."""
        self.__events = list()

    def add_event(self, event: CourseEvent) -> None:
        """Добавляет событие в конец журнала."""
        if not isinstance(event, CourseEvent):
            raise TypeError("В журнал можно добавлять только CourseEvent")
        self.__events.append(event)

    def __len__(self) -> int:
        """Возвращает количество событий."""
        return len(self.__events)

    def __iter__(self):
        """Возвращает итератор по событиям журнала."""
        return iter(self.__events)

    def __getitem__(self, index):
        """Поддерживает получение события по индексу и срезу."""
        return self.__events[index]

    def __str__(self) -> str:
        """Возвращает краткую информацию о журнале."""
        return f"Журнал учебного курса: {len(self)} событий"

    def __repr__(self) -> str:
        """Возвращает отладочное представление журнала."""
        return f"CourseJournal(events={len(self.__events)})"

    def events_for_student(self, student_id: str):
        """Лениво выдает события указанного студента."""
        for event in self.__events:
            if event.student_id == student_id:
                yield event

    def events_by_type(self, event_type: type):
        """Лениво выдает события заданного класса."""
        for event in self.__events:
            if isinstance(event, event_type):
                yield event

    def summary(self) -> dict:
        """Возвращает статистику, не раскрывая внутренний список."""
        result = {
            "total": len(self.__events),
            "by_type": dict(),
            "by_student": dict()
        }

        for event in self.__events:
            type_name = type(event).__name__
            result["by_type"][type_name] = (
                result["by_type"].get(type_name, 0) + 1
            )
            result["by_student"][event.student_id] = (
                result["by_student"].get(event.student_id, 0) + 1
            )

        return result


def render_timeline(events: Iterable) -> str:
    """Формирует временную шкалу, вызывая describe() у каждого события."""
    lines = list()

    for event in events:
        time_text = event.created_at.strftime("%Y-%m-%d %H:%M:%S")
        lines.append(f"[{time_text}] {event.describe()}")

    return "\n".join(lines)


class ScoreView:
    """Итерируемое представление оценок событий сдачи."""

    def __init__(self, journal: CourseJournal):
        """Сохраняет ссылку на журнал, не копируя события."""
        self.journal = journal

    def __iter__(self):
        """При каждом обходе создает новый генератор оценок."""
        for event in self.journal:
            if isinstance(event, SubmissionEvent):
                yield event.submission.score


class FilteredJournalView:
    """Ленивое отфильтрованное представление журнала."""

    def __init__(self, journal: CourseJournal,
                 predicate: Callable[[CourseEvent], bool]):
        """Сохраняет исходный журнал и функцию-фильтр."""
        self.journal = journal
        self.predicate = predicate

    def __iter__(self):
        """Обходит журнал и выдает только подходящие события."""
        for event in self.journal:
            if self.predicate(event):
                yield event


if __name__ == "__main__":
    print("---Расширяемый журнал учебного курса---")

    journal = CourseJournal()


    work1 = Submission("1", "LAB1", 1, 70.0)
    work2 = Submission("1", "LAB1", 2, 90.0, "Исправленная работа")
    work3 = Submission("2", "LAB1", 1, 85.0)
    work4 = Submission("3", "LAB2", 1, 95.0)

    journal.add_event(SubmissionEvent(work1))
    journal.add_event(AttendanceEvent("1", "Лекция 1"))
    journal.add_event(CommentEvent("2", "Хорошая работа!"))
    journal.add_event(SubmissionEvent(work2))
    journal.add_event(AttendanceEvent("2", "Лекция 1", attended=False))
    journal.add_event(SubmissionEvent(work3))
    journal.add_event(CommentEvent("1", "Проверьте оформление отчета"))
    journal.add_event(AttendanceEvent("3", "Практика 1"))
    journal.add_event(SubmissionEvent(work4))
    journal.add_event(CommentEvent("3", "Работа принята"))
    journal.add_event(DeadlineEvent("1", "LAB2", "20.12.2026"))

    print(f"\n{journal}")
    print(f"repr(journal): {repr(journal)}")
    print(f"Количество событий: {len(journal)}")

    print("\n--События студента 1--")
    for event in journal.events_for_student("1"):
        print(event.describe())

    print("\n--События типа SubmissionEvent--")
    for event in journal.events_by_type(SubmissionEvent):
        print(event.describe())

    print("\n--Срез журнала [1:4]--")
    for event in journal[1:4]:
        print(event.describe())

    print("\n--Временная шкала--")
    print(render_timeline(journal))

    print("\n--Статистика ScoreView--")
    scores = ScoreView(journal)
    score_list = list(scores)
    print(f"Оценки: {score_list}")
    print(f"Количество оценок: {len(score_list)}")
    print(f"Средняя оценка: {sum(scores) / len(score_list):.2f}")
    print(f"Повторный обход ScoreView: {list(scores)}")

    def only_attendance(event: CourseEvent) -> bool:
        return isinstance(event, AttendanceEvent)

    attendance_view = FilteredJournalView(journal, only_attendance)
    print("\n--FilteredJournalView: именованная функция--")
    print([event.describe() for event in attendance_view])

    student_view = FilteredJournalView(
        journal,
        lambda event: event.student_id == "2"
    )
    print("\n--FilteredJournalView: lambda для 2--")
    print([event.describe() for event in student_view])
    print("Повторный обход представления:")
    print([event.describe() for event in student_view])

    print("\n--Новое событие DeadlineEvent--")
    deadline = DeadlineEvent("2", "LAB3", "25.12.2026")
    print(render_timeline([deadline]))

    print("\n--Сводная статистика журнала--")
    print(journal.summary())

    print('-----------------------------------------------------------')
