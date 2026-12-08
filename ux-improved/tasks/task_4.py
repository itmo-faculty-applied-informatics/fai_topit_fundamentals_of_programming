"""q4: композиция Course -> Student -> Submission."""
from __future__ import annotations
from collections.abc import Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class Submission:
    """Неизменяемая запись одной попытки сдачи."""
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self) -> None:
        """Проверьте идентификаторы, попытку и балл."""
        if not self.student_id.strip() or not self.laboratory_id.strip():
            raise ValueError("Идентификаторы не должны быть пустыми")
        if self.attempt <= 0:
            raise ValueError("Номер попытки должен быть положительным")
        if not 0 <= self.score <= 100:
            raise ValueError("Балл должен быть от 0 до 100")


class Student:
    """Студент и его попытки сдачи."""
    def __init__(self, student_id: str, name: str) -> None:
        """Проверьте данные; создайте отдельный список _submissions."""
        if not self.is_valid_id(student_id):
            raise ValueError("ID должен быть непустым и не содержать пробелов")
        if not name.strip():
            raise ValueError("Имя не должно быть пустым")
        self.student_id = student_id
        self.name = name.strip()
        self._submissions: list[Submission] = []

    @staticmethod
    def is_valid_id(value: str) -> bool:
        """Непустой ID без любых пробельных символов."""
        return bool(value) and not any(character.isspace() for character in value)

    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> Student:
        """Нормализуйте пробелы имени и вызовите cls."""
        return cls(student_id, " ".join(full_name.split()))

    def add_submission(self, submission: Submission) -> None:
        """Проверьте владельца и уникальность пары работа/попытка."""
        if submission.student_id != self.student_id:
            raise ValueError("Сдача принадлежит другому студенту")
        for previous in self._submissions:
            if (previous.laboratory_id == submission.laboratory_id
                    and previous.attempt == submission.attempt):
                raise ValueError("Такая попытка уже зарегистрирована")
        self._submissions.append(submission)

    @property
    def submissions(self) -> tuple[Submission, ...]:
        """Верните снимок списка сдач."""
        return tuple(self._submissions)

    @property
    def average_score(self) -> float:
        """Среднее всех попыток; для пустого студента 0.0."""
        if not self._submissions:
            return 0.0
        return sum(item.score for item in self._submissions) / len(self._submissions)

    def best_score(self, laboratory_id: str) -> float | None:
        """Лучший балл работы или None."""
        return max((item.score for item in self._submissions
                    if item.laboratory_id == laboratory_id), default=None)

    def sorted_submissions(self) -> list[Submission]:
        """Новый список: попытка возрастает, балл убывает."""
        return sorted(self._submissions, key=lambda item: (item.attempt, -item.score))

    def __len__(self) -> int:
        """Количество попыток."""
        return len(self._submissions)

    def __iter__(self) -> Iterator[Submission]:
        """Обход в порядке добавления."""
        return iter(self._submissions)

    def __str__(self) -> str:
        """Формат: Анна (s1)."""
        return f"{self.name} ({self.student_id})"

    def __repr__(self) -> str:
        """Формат: Student('s1', 'Анна')."""
        return f"Student({self.student_id!r}, {self.name!r})"


class Course:
    """Хранит зарегистрированных студентов по ID."""
    def __init__(self) -> None:
        self._students: dict[str, Student] = {}

    def add_student(self, student: Student) -> None:
        """Добавьте объект; дубликат ID вызывает ValueError."""
        if student.student_id in self._students:
            raise ValueError("Студент с таким ID уже зарегистрирован")
        self._students[student.student_id] = student

    def get_student(self, student_id: str) -> Student:
        """Найдите объект или возбудите KeyError."""
        return self._students[student_id]

    def submit(self, submission: Submission) -> None:
        """Передайте запись зарегистрированному студенту."""
        self.get_student(submission.student_id).add_submission(submission)

    def top_students(self, limit: int = 3) -> list[Student]:
        """Рейтинг по среднему убыванию, затем ID возрастанию."""
        if limit < 0:
            raise ValueError("Количество студентов не может быть отрицательным")
        return sorted(self._students.values(),
                      key=lambda student: (-student.average_score, student.student_id))[:limit]

    def __contains__(self, student_id: str) -> bool:
        """Проверка регистрации ID."""
        return student_id in self._students

    def __len__(self) -> int:
        """Число зарегистрированных студентов."""
        return len(self._students)

    def __iter__(self) -> Iterator[Student]:
        """Обход объектов в порядке регистрации."""
        return iter(self._students.values())
