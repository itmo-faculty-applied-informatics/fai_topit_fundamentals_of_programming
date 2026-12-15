from dataclasses import dataclass
from collections.abc import Iterator


@dataclass(frozen=True)
class Submission:
    """An immutable attempt with validated fields."""
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ''

    def __post_init__(self) -> None:
        if not self.student_id.strip() or not self.laboratory_id.strip():
            raise ValueError('Пустой идентификатор')
        if self.attempt <= 0 or not 0 <= self.score <= 100:
            raise ValueError('Некорректная попытка или оценка')


class Student:
    """Student and their attempts."""

    def __init__(self, student_id: str, name: str):
        if not self.valid_id(student_id) or not name.strip():
            raise ValueError('Некорректный идентификатор или имя')
        self.student_id, self.name = student_id, name
        self._submissions: list[Submission] = []

    @staticmethod
    def valid_id(student_id: str) -> bool:
        """Check that an identifier is nonempty and has no whitespace."""
        return bool(student_id) and not any(c.isspace() for c in student_id)

    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> 'Student':
        """Create a student from a normalized full name."""
        return cls(student_id, ' '.join(full_name.split()))

    def add_submission(self, submission: Submission) -> None:
        """Add an attempt belonging to this student."""
        if submission.student_id != self.student_id:
            raise ValueError('Работа другого студента')
        if any(s.laboratory_id == submission.laboratory_id and s.attempt == submission.attempt for s in self):
            raise ValueError('Повтор номера попытки')
        self._submissions.append(submission)

    @property
    def submissions(self) -> tuple[Submission, ...]:
        """Return an immutable view of the attempts."""
        return tuple(self._submissions)

    @property
    def average_score(self) -> float:
        """Mean across attempts, or zero if empty."""
        return sum(s.score for s in self) / len(self) if len(self) else 0.0

    def best_score(self, laboratory_id: str) -> float | None:
        """Best score for one lab, or None if absent."""
        return max((s.score for s in self if s.laboratory_id == laboratory_id), default=None)

    def sorted_submissions(self) -> list[Submission]:
        """Return attempts sorted by attempt number and score."""
        return sorted(self, key=lambda s: (s.attempt, s.score))

    def __len__(self) -> int:
        return len(self._submissions)

    def __iter__(self) -> Iterator[Submission]:
        return iter(self._submissions)

    def __str__(self) -> str:
        return f'{self.name} ({self.student_id})'

    def __repr__(self) -> str:
        return f'Student({self.student_id!r}, {self.name!r})'


class Course:
    """Registry of students indexed by identifier."""

    def __init__(self):
        self._students: dict[str, Student] = {}

    def add_student(self, student: Student) -> None:
        """Register a unique student."""
        if student.student_id in self:
            raise ValueError('Студент уже существует')
        self._students[student.student_id] = student

    def get_student(self, student_id: str) -> Student:
        """Look up a registered student."""
        return self._students[student_id]

    def submit(self, submission: Submission) -> None:
        """Route an attempt to its owner."""
        self.get_student(submission.student_id).add_submission(submission)

    def top_students(self, limit: int = 3) -> list[Student]:
        """Rank students by average score."""
        return sorted(self, key=lambda s: (-s.average_score, s.student_id))[:max(0, limit)]

    def __contains__(self, student_id: object) -> bool:
        return student_id in self._students

    def __len__(self) -> int:
        return len(self._students)

    def __iter__(self) -> Iterator[Student]:
        return iter(self._students.values())


if __name__ == '__main__':
    course = Course()
    for ident, name in [('s1', 'Анна'), ('s2', 'Иван'), ('s3', 'Ольга')]:
        course.add_student(Student.from_full_name(ident, name))
    for s in [Submission('s1', 'lab1', 1, 60), Submission('s1', 'lab1', 2, 90),
              Submission('s2', 'lab1', 1, 80)]:
        course.submit(s)
    student = course.get_student('s1')
    print(len(course), 's1' in course, list(course))
    print(str(student), repr(student), len(student), list(student))
    print(student.average_score, student.best_score('lab1'))
    print(student.sorted_submissions(), student.submissions)
    print(Submission('s1', 'lab1', 1, 60) == student.submissions[0])
    print(course.top_students())
