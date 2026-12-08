"""Проверки q7–q9; запуск через check.py -q q7 (q8, q9)."""
import inspect
import math
import unittest
from datetime import datetime
from unittest.mock import patch
from tasks import task_2 as t2
from tasks import task_4 as t4
from tasks import task_5 as t5
from tasks import experiments as exp
from tasks import journal_extensions as jx
from tasks import demo


class Q7(unittest.TestCase):
    def test_len_and_repr(self):
        for args in [(2, 11, 3), (5, 0, -2), (0, 0, 1), (0, 5, -1),
                     (-5, 4, 3), (6, 0, -2)]:
            with self.subTest(args=args):
                r = t2.StepRange(*args)
                self.assertEqual(len(r), len(range(*args)))
                self.assertEqual(repr(r), f"StepRange({args[0]}, {args[1]}, {args[2]})")

    def test_contains_arithmetic(self):
        # Перебор запрещён не только в условии: при его попытке тест упадёт.
        with patch.object(t2.StepRange, "__iter__", side_effect=AssertionError("Обход запрещён")):
            for args in [(2, 11, 3), (5, 0, -2), (0, 0, 1), (0, 5, -1)]:
                r = t2.StepRange(*args)
                self.assertEqual(len(r), len(range(*args)))
                for value in range(-2, 14):
                    self.assertEqual(value in r, value in range(*args))
                self.assertNotIn("2", r)

    def test_large(self):
        r = t2.StepRange(0, 10**12, 3)
        self.assertEqual(len(r), (10**12 + 2) // 3)
        self.assertIn(999_999_999_999, r)
        self.assertNotIn(10**12, r)

    def test_membership_experiment(self):
        self.assertEqual(exp.membership_experiment(0, 10, 3, 6),
                         {"found": True, "visited": 3, "arithmetic_found": True})
        self.assertEqual(exp.membership_experiment(0, 10, 3, 7),
                         {"found": False, "visited": 4, "arithmetic_found": False})
        self.assertEqual(exp.membership_experiment(0, 0, 1, 0),
                         {"found": False, "visited": 0, "arithmetic_found": False})


class Q8(unittest.TestCase):
    def test_eager_values_and_validation(self):
        raw = ["10", "", "12.5", "100", "11.5", "13", "9.5"]
        original = raw[:]
        actual = exp.eager_pipeline(iter(raw), 0, 20, 3)
        self.assertIsInstance(actual, list)
        self.assertEqual(len(actual), 3)
        for value, expected in zip(actual, [34/3, 37/3, 34/3]):
            self.assertAlmostEqual(value, expected)
        self.assertEqual(raw, original)
        self.assertEqual(exp.eager_pipeline([], 0, 20, 2), [])
        for args in [([], 2, 1, 1), ([], 0, 1, 0)]:
            with self.assertRaises(ValueError):
                exp.eager_pipeline(*args)
        with self.assertRaises(ValueError):
            exp.eager_pipeline(["bad"], 0, 20, 1)

    def test_memory_result(self):
        result = exp.memory_experiment(30, 3)
        self.assertEqual(set(result), {"lazy_sum", "eager_sum", "lazy_peak", "eager_peak"})
        expected = sum(sum(range(i, i+3))/3 for i in range(28))
        self.assertAlmostEqual(result["lazy_sum"], expected)
        self.assertAlmostEqual(result["eager_sum"], expected)
        for key in ("lazy_peak", "eager_peak"):
            self.assertIs(type(result[key]), int)
            self.assertGreater(result[key], 0)
        empty = exp.memory_experiment(0, 3)
        self.assertEqual(empty["lazy_sum"], 0)
        self.assertEqual(empty["eager_sum"], 0)

    def test_separate_measurements_and_fresh_sources(self):
        calls = []
        def measured(action):
            calls.append(action())
            return calls[-1], 1234
        with patch.object(exp, "measure_peak", side_effect=measured):
            result = exp.memory_experiment(15, 2)
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0], calls[1])
        self.assertGreater(calls[0], 0)
        self.assertEqual(result["lazy_peak"], 1234)
        self.assertEqual(result["eager_peak"], 1234)

    def test_invalid_experiment(self):
        for args in [(-1, 2), (1, 0), (1, -2)]:
            with self.assertRaises(ValueError):
                exp.memory_experiment(*args)

class Q9(unittest.TestCase):
    def test_deadline_polymorphism(self):
        now, due = datetime(2026, 10, 29, 10), datetime(2026, 11, 1, 12)
        event = jx.DeadlineEvent("s1", "lab4", due, now)
        self.assertIsInstance(event, t5.CourseEvent)
        self.assertEqual(event.student_id, "s1")
        self.assertEqual(event.laboratory_id, "lab4")
        self.assertEqual(event.due_at, due)
        self.assertEqual(event.created_at, now)
        self.assertEqual(event.describe(), "s1: срок lab4 до 2026-11-01T12:00:00")
        self.assertEqual(t5.render_timeline([event]),
                         now.isoformat()+" | "+event.describe())

    def test_filtered_live_lazy_independent(self):
        j = t5.CourseJournal()
        a = t5.CommentEvent("s1", "a")
        b = t5.CommentEvent("s2", "b")
        j.add(a)
        j.add(b)
        calls = []
        def predicate(event):
            calls.append(event)
            return event.student_id == "s1"
        view = jx.FilteredJournalView(j, predicate)
        self.assertEqual(calls, [])
        first, second = iter(view), iter(view)
        self.assertTrue(inspect.isgenerator(first))
        self.assertEqual(calls, [])
        self.assertIs(next(first), a)
        self.assertEqual(calls, [a])
        self.assertIs(next(second), a)
        self.assertEqual(list(first), [])
        c = t5.CommentEvent("s1", "c")
        j.add(c)
        self.assertEqual(list(view), [a, c])
        self.assertEqual(list(jx.FilteredJournalView(j, lambda e: e.student_id == "s2")), [b])
        self.assertEqual(list(jx.FilteredJournalView(j, lambda e: False)), [])

    def test_demo_dataset(self):
        course, journal = demo.build_demo()
        self.assertGreaterEqual(len(course), 3)
        self.assertGreaterEqual(len(journal), 10)
        self.assertTrue(all(e.student_id in course for e in journal))
        for event_type in (t5.SubmissionEvent, t5.AttendanceEvent, t5.CommentEvent):
            self.assertTrue(any(isinstance(e, event_type) for e in journal))
        pairs = {}
        for event in journal:
            if isinstance(event, t5.SubmissionEvent):
                s = event.submission
                self.assertIn(s, course.get_student(s.student_id).submissions)
                pairs.setdefault((s.student_id, s.laboratory_id), set()).add(s.attempt)
        self.assertTrue(any(len(attempts) >= 2 for attempts in pairs.values()))
        again_course, again_journal = demo.build_demo()
        self.assertEqual(t5.render_timeline(journal), t5.render_timeline(again_journal))
        self.assertIsNot(course, again_course)

    def test_demo_summary(self):
        course, journal = demo.build_demo()
        student = next(iter(course))
        result = demo.demo_summary(course, journal, student.student_id)
        self.assertEqual(result["student_events"], list(journal.events_for_student(student.student_id)))
        self.assertEqual(result["submissions"], list(journal.events_by_type(t5.SubmissionEvent)))
        self.assertEqual(result["first_three"], journal[:3])
        self.assertEqual(result["timeline"], t5.render_timeline(journal))
        scores = list(t5.ScoreView(journal))
        self.assertEqual(result["score_count"], len(scores))
        self.assertAlmostEqual(result["score_sum"], sum(scores))
        self.assertAlmostEqual(result["score_average"], sum(scores)/len(scores))
        empty = demo.demo_summary(t4.Course(), t5.CourseJournal(), "missing")
        self.assertEqual(empty["score_average"], 0.0)
