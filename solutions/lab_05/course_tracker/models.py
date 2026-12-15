from dataclasses import dataclass, field
from datetime import date, datetime
from math import isfinite
from .exceptions import ValidationError


@dataclass
class Student:
    student_id: str
    full_name: str
    group: str
    registered_at: date = field(default_factory=date.today)
    active: bool = True

    def __post_init__(self):
        if not self.student_id or any(c.isspace() for c in self.student_id):
            raise ValidationError('Некорректный ID студента')
        if not self.full_name.strip() or not self.group.strip():
            raise ValidationError('Имя и группа не могут быть пустыми')
        if not isinstance(self.active, bool):
            raise ValidationError('active должен быть bool')


@dataclass
class Laboratory:
    laboratory_id: str
    title: str
    max_score: float
    deadline: date
    tags: set[str] = field(default_factory=set)
    description: str = ''

    def __post_init__(self):
        if not self.laboratory_id.strip() or not self.title.strip():
            raise ValidationError('Пустой ID или название работы')
        if not isfinite(self.max_score) or self.max_score <= 0:
            raise ValidationError('Максимальный балл должен быть положительным')
        if not isinstance(self.deadline, date):
            raise ValidationError('Некорректная дата')
        normalized = {tag.strip().casefold() for tag in self.tags}
        if '' in normalized:
            raise ValidationError('Пустой тег')
        self.tags = normalized


@dataclass
class Submission:
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    submitted_at: datetime = field(default_factory=datetime.now)
    comment: str = ''
    status: str = 'submitted'

    def __post_init__(self):
        if not self.student_id.strip() or not self.laboratory_id.strip():
            raise ValidationError('Пустой идентификатор')
        if not isinstance(self.attempt, int) or self.attempt <= 0:
            raise ValidationError('Номер попытки должен быть положительным целым')
        if not isfinite(self.score) or self.score < 0:
            raise ValidationError('Некорректный балл')
        if self.status not in {'submitted', 'accepted', 'rejected'}:
            raise ValidationError('Неизвестный статус')
