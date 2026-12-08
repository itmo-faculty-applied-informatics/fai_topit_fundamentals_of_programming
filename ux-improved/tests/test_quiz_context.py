"""Контекст и скрытые ключи сверяются с реальным выполнением Python."""
import ast
import contextlib
import io
import unittest
from labtools import quiz
from tests.test_tools import MemoryPath, fixture


class QuizContext(unittest.TestCase):
    def test_bank_keys_and_history(self):
        blocks = {}
        for question in quiz.QUESTIONS:
            with self.subTest(question=question["id"]):
                self.assertNotIn("???", question["context"])
                block = blocks.setdefault(question["block"], [])
                self.assertEqual([item["id"] for item in question["history"]], block)
                block.append(question["id"])
                namespace = {}
                with contextlib.redirect_stdout(io.StringIO()):
                    for node in ast.parse(question["context"]).body:
                        try:
                            exec(compile(ast.Module(body=[node], type_ignores=[]),
                                         "<quiz-context>", "exec"), namespace)
                        except (TypeError, StopIteration):
                            # Команды относятся к REPL: исключение не завершает сессию.
                            pass
                expression = question["prompt"].split("#")[0].strip()
                capture = io.StringIO()
                try:
                    with contextlib.redirect_stdout(capture):
                        if question["kind"] == "silent":
                            exec(expression, namespace)
                            self.assertEqual(capture.getvalue(), "")
                            answer = ""
                        else:
                            answer = repr(eval(expression, namespace))
                    if question["kind"] == "output":
                        answer = "\n".join(capture.getvalue().splitlines() + [answer])
                except (TypeError, StopIteration):
                    answer = "error"
                self.assertTrue(quiz.answer_matches(answer, question))

    def two_questions(self):
        first = dict(fixture()[0], id="A1", block="A", setup="x = 0",
                     prompt="Первая команда", history=[])
        second = dict(first, id="A2", prompt="Вторая команда",
                      history=[{"id": "A1", "prompt": "Первая команда"}])
        return [first, second]

    def test_setup_is_not_repeated_between_answers(self):
        questions = self.two_questions()
        answers = iter(["42", "42"])
        lines = []
        quiz.run_quiz(lambda _: next(answers), lines.append, MemoryPath(), questions)
        self.assertEqual("\n".join(lines).count("Подготовка: выполнена один раз"), 1)

    def test_resume_shows_prior_commands_and_context_command(self):
        questions = self.two_questions()
        path = MemoryPath()
        quiz.save_result([{"id": "A1", "attempts": 1, "first_correct": True,
                           "correct": True, "done": True, "skipped": False}], path, questions)
        answers = iter(["контекст", "42"])
        lines = []
        quiz.run_quiz(lambda _: next(answers), lines.append, path, questions)
        transcript = "\n".join(lines)
        self.assertIn(">>> Первая команда", transcript)
        self.assertIn("Вопрос 2/2", transcript)
        self.assertEqual(transcript.count("Подготовка: выполнена один раз"), 2)
        self.assertEqual(quiz.read_result(path, questions)["answers"][1]["attempts"], 1)

    def test_empty_bank_does_not_divide_by_zero(self):
        self.assertEqual(quiz.run_quiz(lambda _: "42", lambda _: None, MemoryPath(), []), 2)
