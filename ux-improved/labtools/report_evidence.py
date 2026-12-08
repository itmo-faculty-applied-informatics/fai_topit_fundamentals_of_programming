"""Готовые сценарии сбора фактов. Решения импортируются только при вызове."""
def iterator_trace():
    from tasks.task_2 import StepRange
    r = StepRange(0, 3)
    a, b = iter(r), iter(r)
    rows = []
    for label, iterator in [("next(a)", a), ("next(a)", a), ("next(b)", b)]:
        rows.append({"call": label, "result": next(iterator)})
    return {"calls": rows, "new_pass": list(r), "a_remaining": list(a), "b_remaining": list(b)}


def pipeline_trace():
    from tasks.task_3 import measurement_pipeline
    from tasks.extensions import take, drop, batch
    raw = ["10", "", "12.5", "100", "11.5", "13", "9.5"]
    make = lambda: measurement_pipeline(raw, 0, 20, 3)
    pipeline = make()
    first = [next(pipeline), next(pipeline)]
    rest = list(pipeline)
    return {"first_two": first, "remaining": rest, "exhausted": list(pipeline),
            "new_pipeline": list(make()), "batches": list(batch(drop(1, take(3, make())), 2))}


def model_trace():
    from tasks.task_4 import Student, Submission
    s = Student.from_full_name("s1", "  Анна   Иванова ")
    first = Submission("s1", "lab4", 1, 60)
    s.add_submission(first)
    snapshot = s.submissions
    s.add_submission(Submission("s1", "lab4", 2, 100))
    return {"name": s.name, "attempts": len(s), "average": s.average_score,
            "best": s.best_score("lab4"), "snapshot_length": len(snapshot),
            "equal_by_fields": first == Submission("s1", "lab4", 1, 60),
            "sorted_scores": [x.score for x in s.sorted_submissions()],
            "str": str(s), "repr": repr(s)}


def journal_trace():
    from tasks.demo import build_demo, demo_summary
    from tasks.journal_extensions import DeadlineEvent, FilteredJournalView
    from tasks.task_5 import render_timeline
    from datetime import datetime
    course, journal = build_demo()
    student_id = next(iter(course)).student_id
    before = demo_summary(course, journal, student_id)
    def selected(event):
        return event.student_id == student_id
    view = FilteredJournalView(journal, selected)
    before_count = len(list(view))
    event = DeadlineEvent(student_id, "lab4", datetime(2026, 11, 1, 12),
                          datetime(2026, 10, 29, 10))
    journal.add(event)
    return {"summary": before, "deadline_timeline": render_timeline([event]),
            "named_predicate_before": before_count, "named_predicate_after": len(list(view)),
            "lambda_count": len(list(FilteredJournalView(journal,
                                       lambda e: e.student_id == student_id)))}
