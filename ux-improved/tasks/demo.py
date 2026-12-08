"""q9: самостоятельный демонстрационный сценарий; python -m tasks.demo."""
from datetime import datetime, timedelta
from tasks.task_4 import Course, Student, Submission
from tasks.task_5 import (AttendanceEvent, CommentEvent, CourseJournal,
                          ScoreView, SubmissionEvent, render_timeline)


def build_demo() -> tuple[Course, CourseJournal]:
    """Создайте >=3 студентов и >=10 событий трёх базовых видов.
    Сдачи зарегистрируйте через course.submit; для каждой сдачи — SubmissionEvent.
    У одного студента две попытки одной работы. Используйте фиксированные даты.
    """
    course = Course()
    journal = CourseJournal()
    start = datetime(2026, 10, 29, 10)
    for index, name in enumerate(["Анна", "Борис", "Вера"], start=1):
        student = Student(f"s{index}", name)
        course.add_student(student)
        time = start + timedelta(hours=index - 1)
        journal.add(AttendanceEvent(student.student_id, "Python", time))
        journal.add(CommentEvent(student.student_id, "Практика выполнена", time))
        submission = Submission(student.student_id, "lab4", 1, 50 + index * 10)
        course.submit(submission)
        journal.add(SubmissionEvent(submission, time))
    retry = Submission("s1", "lab4", 2, 90, "Исправлены ошибки")
    course.submit(retry)
    journal.add(SubmissionEvent(retry, start + timedelta(days=1)))
    return course, journal


def demo_summary(course: Course, journal: CourseJournal, student_id: str) -> dict:
    """Покажите объекты через единый результат, а не только печать.
    Ключи:
      student_events — список событий student_id;
      submissions — список всех SubmissionEvent;
      first_three — journal[:3];
      timeline — render_timeline(journal);
      score_count, score_sum, score_average — статистика через ScoreView.
    Для пустого представления score_average равен 0.0.
    """
    scores = ScoreView(journal)
    score_count = sum(1 for _ in scores)
    score_sum = sum(scores)
    return {
        "student_events": list(journal.events_for_student(student_id)),
        "submissions": list(journal.events_by_type(SubmissionEvent)),
        "first_three": journal[:3],
        "timeline": render_timeline(journal),
        "score_count": score_count,
        "score_sum": score_sum,
        "score_average": score_sum / score_count if score_count else 0.0,
    }


if __name__ == "__main__":
    course, journal = build_demo()
    first = next(iter(course))
    print(demo_summary(course, journal, first.student_id))
