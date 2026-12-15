import pytest
from datetime import date
from course_tracker.models import Student, Laboratory, Submission
from course_tracker.exceptions import ValidationError


def test_student_is_created():
    s = Student('s1', 'Анна Смирнова', 'P3120')
    assert s.student_id == 's1'
    assert s.full_name == 'Анна Смирнова'


def test_invalid_student():
    with pytest.raises(ValidationError):
        Student('', 'Анна', 'P3120')
    with pytest.raises(ValidationError):
        Student('s1', ' ', 'P3120')
    with pytest.raises(ValidationError):
        Student('s 1', 'Анна', 'P3120')


def test_lab():
    lab = Laboratory('l1', 'Python', 50, date(2026, 12, 15), {'PYTHON', 'python'})
    assert lab.max_score == 50
    assert lab.tags == {'python'}


def test_invalid_submission():
    for score in (-1, float('nan'), float('inf')):
        with pytest.raises(ValidationError):
            Submission('s1', 'l1', 1, score)
