"""Открытые поведенческие тесты. Запуск: python lab.py -q q1."""
import inspect
import unittest
from dataclasses import FrozenInstanceError
from datetime import datetime
from tasks import task_1 as t1
from tasks import task_2 as t2
from tasks import task_3 as t3
from tasks import task_4 as t4
from tasks import task_5 as t5
from tasks import extensions as ex


class Probe:
    """Одноразовый источник со счётчиком успешно прочитанных значений."""
    def __init__(self, values):
        self.source = iter(values)
        self.read = 0

    def __iter__(self):
        return self

    def __next__(self):
        value = next(self.source)
        self.read += 1
        return value


class Q1(unittest.TestCase):
    def test_sources(self):
        for source, expected in [([], []), ("кот", ["к", "о", "т"]),
                                 ((1, 2), [1, 2]), (range(3), [0, 1, 2])]:
            with self.subTest(source=source):
                self.assertEqual(t1.consume(source), expected)

    def test_remainder(self):
        source = iter([10, 20, 30])
        next(source)
        self.assertEqual(t1.consume(source), [20, 30])
        self.assertEqual(t1.consume(source), [])

    def test_repeat_list(self):
        source = [1, 2]
        self.assertEqual(t1.consume(source), source)
        self.assertEqual(t1.consume(source), source)

    def test_other_error_propagates(self):
        def broken():
            yield 1
            raise ValueError("Источник сломан")
        with self.assertRaises(ValueError):
            t1.consume(broken())


class Q2(unittest.TestCase):
    def test_boundaries(self):
        for args in [(2, 11, 3), (5, 0, -2), (0, 0, 1), (0, 5, -1),
                     (5, 0, 1), (-5, 4, 3), (0, 6, 2), (6, 0, -2)]:
            with self.subTest(args=args):
                self.assertEqual(list(t2.StepRange(*args)), list(range(*args)))

    def test_default_and_zero(self):
        self.assertEqual(list(t2.StepRange(0, 3)), [0, 1, 2])
        with self.assertRaises(ValueError) as caught:
            t2.StepRange(0, 3, 0)
        self.assertTrue(str(caught.exception))

    def test_independent(self):
        r = t2.StepRange(0, 3)
        a, b = iter(r), iter(r)
        self.assertIsInstance(a, t2.StepRangeIterator)
        self.assertIsNot(a, b)
        self.assertIs(iter(a), a)
        self.assertEqual((next(a), next(a), next(b)), (0, 1, 0))
        self.assertEqual(list(r), [0, 1, 2])
        self.assertEqual(list(r), [0, 1, 2])
        self.assertEqual(list(a), [2])
        self.assertEqual(list(b), [1, 2])

    def test_exhaustion(self):
        it = iter(t2.StepRange(1, 2))
        self.assertEqual(next(it), 1)
        for _ in range(3):
            with self.assertRaises(StopIteration):
                next(it)

    def test_large_range_prefix(self):
        it = iter(t2.StepRange(0, 10**12, 3))
        self.assertEqual((next(it), next(it)), (0, 3))


class Q3(unittest.TestCase):
    def test_read(self):
        raw = [" 10.0 ", "", " \t", "-2", "3.5"]
        saved = raw[:]
        self.assertEqual(list(t3.read_measurements(iter(raw))), [10.0, -2.0, 3.5])
        self.assertEqual(raw, saved)
        g = t3.read_measurements(["1", "не число"])
        self.assertEqual(next(g), 1.0)
        with self.assertRaises(ValueError):
            next(g)

    def test_filter(self):
        self.assertEqual(list(t3.filter_range(iter([-1, 0, 5, 10, 11]), 0, 10)),
                         [0, 5, 10])
        self.assertEqual(list(t3.filter_range([2, 3], 2, 2)), [2])
        with self.assertRaises(ValueError):
            next(t3.filter_range([], 5, 2))

    def test_windows(self):
        self.assertEqual(list(t3.moving_average([2, 4, 8], 2)), [3.0, 6.0])
        self.assertEqual(list(t3.moving_average([2, 4], 1)), [2.0, 4.0])
        self.assertEqual(list(t3.moving_average([], 2)), [])
        self.assertEqual(list(t3.moving_average([1], 2)), [])
        for size in [0, -1]:
            with self.assertRaises(ValueError):
                next(t3.moving_average([], size))

    def test_lazy_stages(self):
        for fn, args, data, reads in [
            (t3.read_measurements, (), ["", "2", "3"], 2),
            (t3.filter_range, (0, 10), [99, 2, 3], 2),
            (t3.moving_average, (3,), [1, 2, 3, 4], 3),
        ]:
            with self.subTest(function=fn.__name__):
                p = Probe(data)
                g = fn(p, *args)
                self.assertTrue(inspect.isgenerator(g), "Нужна функция с yield")
                self.assertEqual(p.read, 0, "Источник прочитан до next")
                next(g)
                self.assertEqual(p.read, reads, "Прочитаны лишние данные")

    def test_pipeline(self):
        raw = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]
        p = Probe(raw)
        g = t3.measurement_pipeline(p, 0, 20, 3)
        self.assertEqual(p.read, 0)
        self.assertAlmostEqual(next(g), 34 / 3, places=9)
        self.assertEqual(p.read, 5)
        self.assertAlmostEqual(next(g), 37 / 3, places=9)
        rest = list(g)
        self.assertEqual(len(rest), 1)
        self.assertAlmostEqual(rest[0], 34 / 3, places=9)
        self.assertEqual(list(g), [])

    def test_comprehensions(self):
        self.assertEqual(t3.even_squares(6), [4, 16, 36])
        self.assertEqual(t3.nonempty_lengths(iter(["", " ", "кот", "дом"])), {1, 3})
        self.assertEqual(t3.square_table(3), {1: 1, 2: 4, 3: 9})
        self.assertEqual(t3.sum_squares(3), 14)
        self.assertEqual(t3.even_squares(20), [x*x for x in range(2, 21, 2)])
        self.assertEqual(t3.square_table(10), {x: x*x for x in range(1, 11)})
        self.assertEqual(t3.sum_squares(100_000), 100_000 * 100_001 * 200_001 // 6)
        self.assertEqual(t3.even_squares(0), [])
        self.assertEqual(t3.square_table(0), {})
        self.assertEqual(t3.sum_squares(0), 0)


class Q4(unittest.TestCase):
    def test_submission_validation(self):
        for changes in [dict(student_id=" "), dict(laboratory_id=""),
                        dict(attempt=0), dict(score=-1), dict(score=101),
                        dict(score=float("nan"))]:
            data = dict(student_id="s1", laboratory_id="lab4", attempt=1, score=80)
            data.update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError) as caught:
                t4.Submission(**data)
            self.assertTrue(str(caught.exception))
        self.assertEqual(t4.Submission("s1", "lab4", 1, 0).score, 0)
        self.assertEqual(t4.Submission("s1", "lab4", 1, 100).score, 100)

    def test_submission_value(self):
        a = t4.Submission("s1", "lab4", 1, 80)
        self.assertEqual(a, t4.Submission("s1", "lab4", 1, 80))
        self.assertNotEqual(a, t4.Submission("s1", "lab4", 2, 80))
        with self.assertRaises(FrozenInstanceError):
            a.score = 100

    def test_student_construction(self):
        self.assertTrue(t4.Student.is_valid_id("s-1"))
        for value in ["", " ", "s 1", "s\t1", "s\n1"]:
            self.assertFalse(t4.Student.is_valid_id(value))
            with self.assertRaises(ValueError):
                t4.Student(value, "Анна")
        with self.assertRaises(ValueError):
            t4.Student("s1", "  ")
        s = t4.Student("s1", " Анна ")
        self.assertEqual(str(s), "Анна (s1)")
        self.assertEqual(repr(s), "Student('s1', 'Анна')")
        class SpecialStudent(t4.Student):
            pass
        s = SpecialStudent.from_full_name("s2", "  Анна \t Иванова ")
        self.assertIsInstance(s, SpecialStudent)
        self.assertEqual(s.name, "Анна Иванова")

    def test_student_submissions(self):
        s = t4.Student("s1", "Анна")
        other = t4.Student("s2", "Борис")
        self.assertEqual(s.average_score, 0.0)
        self.assertIsNone(s.best_score("lab4"))
        a = t4.Submission("s1", "lab4", 1, 60)
        b = t4.Submission("s1", "lab4", 2, 100)
        self.assertIsNone(s.add_submission(a))
        snapshot = s.submissions
        s.add_submission(b)
        self.assertEqual(snapshot, (a,))
        self.assertEqual(s.submissions, (a, b))
        self.assertEqual(list(s), [a, b])
        self.assertEqual(list(s), [a, b])
        self.assertEqual(len(s), 2)
        self.assertEqual(len(other), 0)
        self.assertEqual(s.average_score, 80.0)
        self.assertEqual(s.best_score("lab4"), 100)
        for wrong in [a, t4.Submission("s2", "lab4", 1, 50)]:
            with self.assertRaises(ValueError):
                s.add_submission(wrong)
        self.assertEqual(len(s), 2)

    def test_sort(self):
        s = t4.Student("s1", "Анна")
        values = [t4.Submission("s1", "a", 2, 60),
                  t4.Submission("s1", "b", 1, 70),
                  t4.Submission("s1", "c", 1, 90),
                  t4.Submission("s1", "d", 1, 90)]
        for value in values:
            s.add_submission(value)
        result = s.sorted_submissions()
        self.assertEqual(result, [values[2], values[3], values[1], values[0]])
        result.clear()
        self.assertEqual(list(s), values)

    def test_course(self):
        c = t4.Course()
        b, a, z = (t4.Student(i, i) for i in ["b", "a", "z"])
        for s in [b, a, z]:
            self.assertIsNone(c.add_student(s))
        self.assertEqual(len(c), 3)
        self.assertIn("a", c)
        self.assertNotIn("missing", c)
        self.assertIs(c.get_student("a"), a)
        self.assertEqual(list(c), [b, a, z])
        with self.assertRaises(ValueError):
            c.add_student(t4.Student("a", "Другое имя"))
        with self.assertRaises(KeyError):
            c.get_student("missing")
        with self.assertRaises(KeyError):
            c.submit(t4.Submission("missing", "lab4", 1, 90))
        self.assertIsNone(c.submit(t4.Submission("a", "lab4", 1, 80)))
        c.submit(t4.Submission("b", "lab4", 1, 80))
        self.assertEqual(c.top_students(), [a, b, z])
        self.assertEqual(c.top_students(1), [a])
        self.assertEqual(c.top_students(0), [])
        with self.assertRaises(ValueError):
            c.top_students(-1)
        result = c.top_students(20)
        result.clear()
        self.assertEqual(len(c), 3)


class Q5(unittest.TestCase):
    def make_events(self):
        time = datetime(2026, 10, 29, 10)
        return [t5.SubmissionEvent(t4.Submission("s1", "lab4", 1, 80), time),
                t5.AttendanceEvent("s2", "Python", time),
                t5.CommentEvent("s1", "Хорошо", time)]

    def test_interface(self):
        with self.assertRaises(TypeError):
            t5.CourseEvent()
        events = self.make_events()
        self.assertEqual([e.student_id for e in events], ["s1", "s2", "s1"])
        self.assertEqual([e.describe() for e in events],
                         ["s1: lab4, попытка 1, балл 80",
                          "s2: посещение Python", "s1: комментарий Хорошо"])
        self.assertTrue(all(isinstance(e, t5.CourseEvent) for e in events))
        self.assertEqual(events[0].created_at, datetime(2026, 10, 29, 10))
        self.assertIsInstance(t5.CommentEvent("s1", "Текст").created_at, datetime)

    def test_journal(self):
        j = t5.CourseJournal()
        self.assertEqual(j.summary(), {})
        events = self.make_events()
        for e in events:
            self.assertIsNone(j.add(e))
        self.assertEqual(len(j), 3)
        self.assertEqual(list(j), events)
        self.assertEqual(list(j), events)
        self.assertIs(j[-1], events[-1])
        self.assertIs(j[0], events[0])
        with self.assertRaises(IndexError):
            _ = j[3]
        result = j[1:]
        self.assertEqual(result, events[1:])
        result.clear()
        self.assertEqual(len(j), 3)
        self.assertEqual(str(j), "CourseJournal(events=3)")
        self.assertEqual(repr(j), "CourseJournal(events=3)")
        summary = j.summary()
        self.assertEqual(summary, {"SubmissionEvent": 1, "AttendanceEvent": 1,
                                   "CommentEvent": 1})
        summary.clear()
        self.assertEqual(len(j.summary()), 3)

    def test_filters(self):
        j = t5.CourseJournal()
        events = self.make_events()
        for e in events:
            j.add(e)
        g = j.events_for_student("s1")
        self.assertTrue(inspect.isgenerator(g))
        self.assertEqual(list(g), [events[0], events[2]])
        self.assertEqual(list(j.events_for_student("missing")), [])
        g = j.events_by_type(t5.CourseEvent)
        self.assertTrue(inspect.isgenerator(g))
        self.assertEqual(list(g), events)
        self.assertEqual(list(j.events_by_type(t5.SubmissionEvent)), events[:1])

    def test_timeline_polymorphic(self):
        class NewEvent(t5.CourseEvent):
            @property
            def student_id(self):
                return "s3"
            def describe(self):
                return "Новое событие"
        event = NewEvent(datetime(2026, 10, 29, 10))
        self.assertEqual(t5.render_timeline(iter([event])),
                         "2026-10-29T10:00:00 | Новое событие")
        self.assertEqual(t5.render_timeline([]), "")
        events = self.make_events()
        self.assertEqual(t5.render_timeline(events),
                         "\n".join(e.created_at.isoformat() + " | " + e.describe()
                                   for e in events))

    def test_score_view_live_and_lazy(self):
        class CountedJournal(t5.CourseJournal):
            reads = 0
            def __iter__(self):
                for e in super().__iter__():
                    self.reads += 1
                    yield e
        j = CountedJournal()
        events = self.make_events()
        for e in events:
            j.add(e)
        view = t5.ScoreView(j)
        self.assertEqual(j.reads, 0)
        a = iter(view)
        self.assertEqual(j.reads, 0)
        self.assertEqual(next(a), 80)
        self.assertEqual(j.reads, 1)
        self.assertEqual(list(a), [])
        self.assertEqual(list(view), [80])
        class Bonus(t5.SubmissionEvent):
            pass
        j.add(Bonus(t4.Submission("s1", "lab4", 2, 90)))
        self.assertEqual(list(view), [80, 90])


class Q6(unittest.TestCase):
    def test_enumerate_zip(self):
        self.assertEqual(list(ex.my_enumerate(iter("ab"), -2)), [(-2, "a"), (-1, "b")])
        self.assertEqual(list(ex.my_enumerate([])), [])
        self.assertEqual(list(ex.my_enumerate(t2.StepRange(2, 7, 2))),
                         [(0, 2), (1, 4), (2, 6)])
        self.assertEqual(list(ex.my_zip("ab", iter([1, 2, 3]))), [("a", 1), ("b", 2)])
        self.assertEqual(list(ex.my_zip([], [1])), [])
        self.assertEqual(list(ex.my_zip([1], [])), [])
        self.assertEqual(list(ex.my_zip((x for x in [1, 2]), [3])), [(1, 3)])
        self.assertEqual(list(ex.my_zip(t2.StepRange(0, 3), "ab")), [(0, "a"), (1, "b")])

    def test_take_drop_batch(self):
        self.assertEqual(list(ex.take(5, [1, 2])), [1, 2])
        self.assertEqual(list(ex.drop(5, [1, 2])), [])
        self.assertEqual(list(ex.drop(0, [1, 2])), [1, 2])
        self.assertEqual(list(ex.batch(range(5), 2)), [[0, 1], [2, 3], [4]])
        self.assertEqual(list(ex.batch([], 2)), [])
        result = ex.batch(ex.drop(1, ex.take(6, iter(range(10)))), 2)
        self.assertEqual(list(result), [[1, 2], [3, 4], [5]])
        processed = t3.measurement_pipeline(["2", "4", "6", "8"], 0, 10, 2)
        self.assertEqual(list(ex.batch(ex.drop(1, ex.take(3, processed)), 2)), [[5.0, 7.0]])

    def test_invalid(self):
        for g in [ex.take(-1, []), ex.drop(-1, []),
                  ex.batch([], 0), ex.batch([], -2)]:
            with self.assertRaises(ValueError):
                next(g)

    def test_no_extra_read(self):
        for n in [0, 2]:
            p = Probe(range(5))
            g = ex.take(n, p)
            self.assertEqual(p.read, 0)
            self.assertEqual(list(g), list(range(n)))
            self.assertEqual(p.read, n)

    def test_generator_and_laziness(self):
        for fn in [lambda p: ex.my_enumerate(p), lambda p: ex.my_zip(p, [1, 2]),
                   lambda p: ex.take(1, p), lambda p: ex.drop(1, p),
                   lambda p: ex.batch(p, 2)]:
            p = Probe(range(5))
            g = fn(p)
            self.assertTrue(inspect.isgenerator(g))
            self.assertEqual(p.read, 0)
            next(g)
            self.assertLessEqual(p.read, 2)


    def test_zip_any_arity(self):
        self.assertEqual(list(ex.my_zip()), [])
        self.assertEqual(list(ex.my_zip("ab")), [("a",), ("b",)])
        self.assertEqual(list(ex.my_zip("ab", [1, 2, 3], iter([True]))), [("a", 1, True)])
        shared = iter(range(5))
        self.assertEqual(list(ex.my_zip(shared, shared)), [(0, 1), (2, 3)])
        first, second = iter([1, 2]), iter([])
        self.assertEqual(list(ex.my_zip(first, second)), [])
        self.assertEqual(next(first), 2, "Чтение идёт слева направо")


    def test_map_any_arity(self):
        self.assertEqual(list(ex.my_map(lambda x: x*x, iter([2, 3]))), [4, 9])
        self.assertEqual(list(ex.my_map(lambda *xs: sum(xs), [1, 2], [10, 20], [100])), [111])
        with self.assertRaises(TypeError):
            next(ex.my_map(str))
        def broken(x):
            raise ValueError("expected")
        with self.assertRaises(ValueError):
            next(ex.my_map(broken, [1]))
        calls, p = [], Probe([1, 2, 3])
        def record(x):
            calls.append(x)
            return x+10
        g = ex.my_map(record, p)
        self.assertTrue(inspect.isgenerator(g))
        self.assertEqual(calls, [])
        self.assertEqual(p.read, 0)
        self.assertEqual(next(g), 11)
        self.assertEqual(calls, [1])
        self.assertEqual(p.read, 1)


    def test_chain_any_arity(self):
        self.assertEqual(list(ex.my_chain()), [])
        self.assertEqual(list(ex.my_chain([1])), [1])
        self.assertEqual(list(ex.my_chain([], "ab", iter([3]), [])), ["a", "b", 3])
        class Later:
            def __iter__(self):
                raise ValueError("Поздний источник начали читать")
        g = ex.my_chain(iter([1, 2]), Later())
        self.assertTrue(inspect.isgenerator(g))
        self.assertEqual(next(g), 1)
        self.assertEqual(next(g), 2)
        with self.assertRaises(ValueError):
            next(g)
