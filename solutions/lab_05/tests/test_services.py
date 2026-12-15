import pytest
from datetime import date
from course_tracker.models import Student, Laboratory
from course_tracker.services import Course
from course_tracker.exceptions import ValidationError, DuplicateError
from course_tracker.storage import to_dict, from_dict


def course():
    c = Course()
    c.add_student(Student('s1', 'Анна', 'P3120'))
    for ident in ('l1', 'l2'):
        c.add_lab(Laboratory(ident, 'Python', 100, date(2026, 12, 15)))
    return c


def test_duplicate():
    c = course()
    with pytest.raises(DuplicateError):
        c.add_student(Student('s1', 'Иван', 'P3120'))


def test_score_limit():
    c = course()
    with pytest.raises(ValidationError):
        c.submit('s1', 'l1', 101)


def test_attempts_and_best():
    c = course()
    assert c.submit('s1', 'l1', 60).attempt == 1
    assert c.submit('s1', 'l1', 90).attempt == 2
    assert c.best_score('s1', 'l1') == 90


def test_average():
    c = course()
    c.submit('s1', 'l1', 60)
    c.submit('s1', 'l2', 90)
    assert c.average_score('s1') == pytest.approx(75)


def test_missing():
    c = course()
    c.submit('s1', 'l1', 60)
    assert c.missing('s1') == ['l1', 'l2']
    c.set_status('s1', 'l1', 1, 'accepted')
    assert c.missing('s1') == ['l2']


def test_rollback_and_snapshot():
    c = course()
    snap = c.snapshot()
    with pytest.raises(ValidationError):
        with c.transaction():
            c.submit('s1', 'l1', 70)
            c.submit('s1', 'l1', 101)
    assert len(c.submissions) == 0
    c.get_student('s1').active = False
    assert snap.get_student('s1').active
    c.restore(snap)
    assert c.get_student('s1').active
    c.get_student('s1').active = False
    assert snap.get_student('s1').active


def test_ties():
    c = course()
    c.add_student(Student('s2', 'Иван', 'P3120'))
    assert len(c.top(1)) == 2


def test_roundtrip_and_independent_iterators():
    c = course()
    c.submit('s1', 'l1', 60)
    c.submit('s1', 'l1', 80)
    a, b = c.history('s1'), c.history('s1')
    assert next(a).attempt == next(b).attempt == 1
    assert next(a).attempt == next(b).attempt == 2
    assert to_dict(from_dict(to_dict(c))) == to_dict(c)


def test_large_score_distribution():
    c = course()
    c.add_lab(Laboratory('big', 'Большая шкала', 1e308, date(2026, 12, 15)))
    c.submit('s1', 'big', 1e308)
    assert c.lab_report('big')['distribution']['75–100%'] == 1
