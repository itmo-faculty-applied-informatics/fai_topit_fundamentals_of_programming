"""Тесты инфраструктуры на искусственных вопросах, без ключа учебной разминки."""
import json
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from labtools import quiz
from labtools import grade
from labtools import check
from tasks import experiments


class MemoryPath:
    def __init__(self):
        self.text = None
    def write_text(self, text, encoding=None):
        self.text = text
    def read_text(self, encoding=None):
        if self.text is None:
            raise FileNotFoundError
        return self.text


def fixture():
    # Этот вопрос используется только для проверки механики диалога.
    kind, answer, salt = "value", "42", "12" * 16
    return [{"id": "TEST", "context": "# Искусственный тест",
             "prompt": "Введите число из тестового условия", "kind": kind,
             "salt": salt, "digest": quiz.answer_digest(answer, kind, salt)}]


class Tools(unittest.TestCase):
    def test_atomic_save_failure_keeps_old_result(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"progress.json"
            path.write_text("previous content", encoding="utf-8")
            with patch.object(Path, "replace", side_effect=OSError("disk error")):
                with self.assertRaises(OSError):
                    quiz.save_result([], path, fixture())
            self.assertEqual(path.read_text(encoding="utf-8"), "previous content")
            self.assertEqual(list(Path(folder).glob("*.tmp")), [])

    def test_loader_syntax_error_is_explained(self):
        with patch("labtools.check.unittest.TestLoader") as loader, patch("builtins.print") as output:
            loader.return_value.loadTestsFromName.side_effect = SyntaxError("bad source")
            self.assertEqual(check.run_tests("q1"), 2)
        self.assertIn("SyntaxError", str(output.call_args_list))

    def test_menu_survives_report_error(self):
        with patch("builtins.input", side_effect=["4", "0"]), \
                patch("builtins.print") as output, \
                patch("labtools.report.generate_report", side_effect=ValueError("bad profile")):
            self.assertEqual(check.menu(), 0)
        self.assertIn("Действие не завершено", str(output.call_args_list))

    def test_measure_cleanup(self):
        def broken():
            raise ValueError("expected")
        with self.assertRaises(ValueError):
            experiments.measure_peak(broken)
        self.assertFalse(experiments.tracemalloc.is_tracing())

    def test_normalize_and_no_execution(self):
        self.assertEqual(quiz.normalize("[4,9]", "value"), quiz.normalize("[4, 9]", "value"))
        self.assertNotEqual(quiz.normalize("True", "value"), quiz.normalize("1", "value"))
        self.assertEqual(quiz.normalize("ничего", "silent"), ["silent"])
        self.assertEqual(quiz.normalize("текст\n42", "output"),
                         ["output", ["текст"], ["int", 42]])
        self.assertEqual(quiz.normalize("__import__('os').getcwd()", "value"),
                         ["value", ["str", "__import__('os').getcwd()"]])

    def test_salted_key_and_format(self):
        q = fixture()[0]
        self.assertTrue(quiz.answer_matches("42", q))
        self.assertFalse(quiz.answer_matches("41", q))
        self.assertFalse(quiz.answer_matches("ERROR", q))
        self.assertFalse(quiz.answer_matches("40+2", q))
        self.assertNotEqual(q["digest"], quiz.answer_digest("42", q["kind"], "13"*16))
        self.assertTrue(all("expected" not in item and "answer" not in item for item in quiz.QUESTIONS))

    def test_full_dialogue(self):
        path, lines = MemoryPath(), []
        self.assertEqual(quiz.run_quiz(lambda _: "42", lines.append, path, fixture()), 0)
        data = quiz.read_result(path, fixture())
        self.assertTrue(data["completed"])
        self.assertTrue(data["answers"][0]["first_correct"])

    def test_no_answer_on_skip(self):
        path, lines = MemoryPath(), []
        quiz.run_quiz(lambda _: "пропуск", lines.append, path, fixture())
        self.assertFalse(quiz.read_result(path, fixture())["answers"][0]["first_correct"])
        self.assertNotIn("Правильный ответ", "\n".join(lines))

    def test_help_wrong_exit_resume(self):
        path = MemoryPath()
        commands = iter(["помощь", "41", "выход"])
        self.assertEqual(quiz.run_quiz(lambda _: next(commands), lambda _: None, path, fixture()), 1)
        record = quiz.read_result(path, fixture())["answers"][0]
        self.assertEqual(record["attempts"], 1)
        self.assertFalse(record["done"])
        self.assertEqual(quiz.run_quiz(lambda _: "42", lambda _: None, path, fixture()), 0)
        record = quiz.read_result(path, fixture())["answers"][0]
        self.assertEqual(record["attempts"], 2)
        self.assertFalse(record["first_correct"])
        self.assertTrue(record["correct"])

    def test_unlimited_attempts_and_no_restart(self):
        path = MemoryPath()
        commands = iter(["41"] * 12 + ["42"])
        quiz.run_quiz(lambda _: next(commands), lambda _: None, path, fixture())
        record = quiz.read_result(path, fixture())["answers"][0]
        self.assertEqual(record["attempts"], 13)
        self.assertTrue(record["correct"])
        self.assertFalse(record["first_correct"])
        def should_not_ask(_):
            self.fail("Завершённые вопросы не повторяются")
        quiz.run_quiz(should_not_ask, lambda _: None, path, fixture())

    def test_format_errors_and_context_do_not_count(self):
        path, lines = MemoryPath(), []
        commands = iter(["40+2", "[1,,]", "контекст", "помощь", "42"])
        quiz.run_quiz(lambda _: next(commands), lines.append, path, fixture())
        record = quiz.read_result(path, fixture())["answers"][0]
        self.assertEqual(record["attempts"], 1)
        self.assertTrue(record["first_correct"])
        self.assertIn("Попытка не засчитана", "\n".join(lines))

    def test_error_guess_is_an_answer(self):
        path = MemoryPath()
        commands = iter(["error", "42"])
        quiz.run_quiz(lambda _: next(commands), lambda _: None, path, fixture())
        record = quiz.read_result(path, fixture())["answers"][0]
        self.assertEqual(record["attempts"], 2)
        self.assertFalse(record["first_correct"])

    def test_migrate_old_exhausted_question(self):
        path = MemoryPath()
        questions = fixture() + [dict(fixture()[0], id="NEXT")]
        path.text = json.dumps({"version": 2, "completed": True, "answers": [
            {"id": "TEST", "attempts": 3, "first_correct": False,
             "correct": False, "done": True},
            {"id": "NEXT", "attempts": 1, "first_correct": True,
             "correct": True, "done": True}]})
        migrated = quiz.read_result(path, questions)
        self.assertEqual(migrated["version"], quiz.VERSION)
        self.assertFalse(migrated["completed"])
        self.assertFalse(migrated["answers"][0]["done"])
        quiz.run_quiz(lambda _: "42", lambda _: None, path, questions)
        data = quiz.read_result(path, questions)
        self.assertTrue(data["completed"])
        self.assertEqual(data["answers"][0]["attempts"], 4)
        self.assertFalse(data["answers"][0]["first_correct"])
        self.assertTrue(data["answers"][1]["first_correct"])

    def test_migrate_explicit_skip(self):
        path = MemoryPath()
        path.text = json.dumps({"version": 2, "completed": True, "answers": [
            {"id": "TEST", "attempts": 1, "first_correct": False,
             "correct": False, "done": True}]})
        record = quiz.read_result(path, fixture())["answers"][0]
        self.assertTrue(record["done"])
        self.assertTrue(record["skipped"])

    def test_resume_large_attempt_count(self):
        path = MemoryPath()
        path.text = json.dumps({"version": quiz.VERSION, "completed": False, "answers": [
            {"id": "TEST", "attempts": 10_000, "first_correct": False,
             "correct": False, "done": False, "skipped": False}]})
        quiz.run_quiz(lambda _: "42", lambda _: None, path, fixture())
        self.assertEqual(quiz.read_result(path, fixture())["answers"][0]["attempts"], 10_001)

    def test_eof_and_invalid_saved_result(self):
        path = MemoryPath()
        def eof(_):
            raise EOFError
        self.assertEqual(quiz.run_quiz(eof, lambda _: None, path, fixture()), 1)
        self.assertFalse(quiz.read_result(path, fixture())["completed"])
        for content in ["not JSON", "[]", '{"version": 1}', json.dumps({
                "version": quiz.VERSION, "completed": True, "answers": []})]:
            path.text = content
            self.assertEqual(quiz.run_quiz(lambda _: "42", lambda _: None, path, fixture()), 2)
            self.assertEqual(path.text, content)

    def test_marks(self):
        for points, mark in [(0, 2), (5.99, 2), (6, 3), (7.99, 3),
                             (8, 4), (9.99, 4), (10, 5), (12, 5)]:
            self.assertEqual(grade.mark_for(points), mark)
        self.assertEqual(sum(grade.WEIGHTS.values()), 11)
        self.assertEqual(set(grade.WEIGHTS), set(check.GROUPS))

    def test_subtests_scoring(self):
        class Sample(unittest.TestCase):
            def test_success(self):
                pass
            def test_subtest_failure(self):
                with self.subTest(case=1):
                    self.assertEqual(1, 2)
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(Sample)
        with patch("labtools.grade.unittest.TestLoader") as loader:
            loader.return_value.errors = []
            loader.return_value.loadTestsFromName.return_value = suite
            result = grade.grade_group("q2")
        self.assertEqual(result["passed"], 1)
        self.assertEqual(result["total"], 2)
        self.assertEqual(result["points"], grade.WEIGHTS["q2"]/2)

    def test_broken_import(self):
        with patch("labtools.grade.unittest.TestLoader") as loader:
            loader.return_value.loadTestsFromName.side_effect = SyntaxError("bad")
            result = grade.grade_group("q1")
        self.assertEqual(result["points"], 0)
        self.assertIn("SyntaxError", result["problem"])

    def test_full_score_report(self):
        def full(group):
            return {"passed": 1, "total": 1,
                    "points": grade.WEIGHTS[group], "problem": ""}
        data = {"completed": True, "answers": [{"first_correct": True}] * len(quiz.QUESTIONS)}
        with patch("labtools.grade.grade_group", side_effect=full), \
                patch("labtools.grade.load_result", return_value=data):
            self.assertEqual(grade.report(lambda _: None), 12)

    def test_menu_and_cli(self):
        with patch("builtins.input", side_effect=["bad", "0"]), patch("builtins.print"):
            self.assertEqual(check.menu(), 0)
        with patch("sys.argv", ["lab.py", "--test"]), \
                patch("labtools.check.run_tests", return_value=1) as runner:
            self.assertEqual(check.main(), 1)
            runner.assert_called_once_with(None)
