"""Проверка правил ввода на искусственных вопросах, без ответов учебной разминки."""
import unittest
from labtools import quiz
from tests.test_tools import MemoryPath


def question(kind, expected, **extra):
    salt = "34" * 16
    return dict(id="TEST", context="# Тест диалога", prompt="Тестовый вопрос",
                kind=kind, salt=salt, digest=quiz.answer_digest(expected, kind, salt), **extra)


class SimpleInput(unittest.TestCase):
    def run_dialogue(self, item, commands, path=None):
        path = MemoryPath() if path is None else path
        commands = iter(commands)
        prompts, lines = [], []

        def answer(prompt):
            prompts.append(prompt)
            return next(commands)

        status = quiz.run_quiz(answer, lines.append, path, [item])
        return status, quiz.read_result(path, [item])["answers"][0], prompts, lines

    def test_error_aliases(self):
        item = question("value", "error")
        for answer in ["error", "ERROR", "Error", "err", "ошибка", "TypeError", "'error'"]:
            with self.subTest(answer=answer):
                self.assertTrue(quiz.answer_matches(answer, item))

    def test_enter_for_no_output(self):
        status, record, _, _ = self.run_dialogue(question("silent", ""), [""])
        self.assertEqual(status, 0)
        self.assertTrue(record["first_correct"])

    def test_output_lines_are_one_attempt(self):
        item = question("output", "текст\n42", output_lines=2)
        status, record, prompts, _ = self.run_dialogue(item, ["текст", "42"])
        self.assertEqual(status, 0)
        self.assertEqual(record["attempts"], 1)
        self.assertTrue(record["first_correct"])
        self.assertEqual(prompts, ["Строка 1/2: ", "Строка 2/2: "])

    def test_output_quotes_only_produce_hint(self):
        item = question("output", "текст\n42", output_lines=2)
        _, record, _, lines = self.run_dialogue(item, ["'текст'", "'42'"])
        self.assertTrue(record["first_correct"])
        self.assertIn("Запись как у Python", "\n".join(lines))

    def test_resume_partial_output(self):
        item = question("output", "текст\n42", output_lines=2)
        path = MemoryPath()
        status, record, _, _ = self.run_dialogue(item, ["текст", "выход"], path)
        self.assertEqual(status, 1)
        self.assertEqual(record["attempts"], 0)
        self.assertEqual(record["pending_lines"], ["текст"])
        status, record, prompts, _ = self.run_dialogue(item, ["42"], path)
        self.assertEqual(status, 0)
        self.assertEqual(prompts, ["Строка 2/2: "])
        self.assertTrue(record["first_correct"])
        self.assertEqual(record["pending_lines"], [])

    def test_help_between_lines(self):
        item = question("output", "текст\n42", output_lines=2)
        _, record, _, _ = self.run_dialogue(item, ["текст", "помощь", "контекст", "42"])
        self.assertTrue(record["first_correct"])
        self.assertEqual(record["attempts"], 1)

    def test_empty_printed_line(self):
        item = question("output", "\n42", output_lines=2)
        _, record, _, _ = self.run_dialogue(item, ["", "42"])
        self.assertTrue(record["first_correct"])

    def test_bare_strings_and_both_quote_styles(self):
        item = question("value", "'кот'")
        for answer in ["кот", "'кот'", '"кот"']:
            with self.subTest(answer=answer):
                _, record, _, lines = self.run_dialogue(item, [answer])
                self.assertTrue(record["first_correct"])
                if answer == "кот":
                    self.assertIn("Запись как у Python", "\n".join(lines))

    def test_quote_characters_are_string_content(self):
        for text in ["'", '"', "'\"", 'Он сказал "да"', "два слова"]:
            with self.subTest(text=text):
                item = question("value", repr(text))
                accepted, hint = quiz.check_answer(text, item)
                self.assertTrue(accepted)
                self.assertIn(repr(text), hint)

    def test_quotes_in_containers_and_around_numbers(self):
        for expected, answer in [("['кот', 'пёс']", "[кот, пёс]"),
                                 ("[1, 2]", "['1', '2']"), ("42", "'42'")]:
            with self.subTest(answer=answer):
                accepted, hint = quiz.check_answer(answer, question("value", expected))
                self.assertTrue(accepted)
                self.assertTrue(hint)

    def test_wrong_string_counts_as_attempt(self):
        _, record, _, _ = self.run_dialogue(question("value", "'кот'"), ["пёс", "кот"])
        self.assertEqual(record["attempts"], 2)
        self.assertFalse(record["first_correct"])

    def test_error_guess_does_not_wait_for_another_line(self):
        item = question("output", "текст\n42", output_lines=2)
        _, record, prompts, _ = self.run_dialogue(item, ["error", "текст", "42"])
        self.assertEqual(record["attempts"], 2)
        self.assertEqual(prompts, ["Строка 1/2: ", "Строка 1/2: ", "Строка 2/2: "])
