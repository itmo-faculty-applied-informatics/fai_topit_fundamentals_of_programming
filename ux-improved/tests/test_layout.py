"""Проверки запуска после переноса модулей в пакеты."""
import importlib
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from labtools import check, quiz
from labtools.paths import ROOT, CONFIG_NAME, REPORT_NAME, RESULTS


class PackageLayout(unittest.TestCase):
    def test_launcher_from_another_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run(
                [sys.executable, "-X", "utf8", "-B", str(ROOT/"lab.py"), "--list"],
                cwd=folder, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("q9:", result.stdout)

    def test_report_cli_dispatch(self):
        args = ["lab.py", "--report", "--student", "Иван", "--group", "ИВТ",
                "--non-interactive"]
        with patch("sys.argv", args), patch("labtools.report.generate_report") as generate:
            self.assertEqual(check.main(), 0)
        generate.assert_called_once_with(config_name=CONFIG_NAME, output=REPORT_NAME,
                                         student="Иван", group="ИВТ", interactive=False)

    def test_verify_cli_dispatch(self):
        for errors, expected in [([], 0), (["Файл изменён"], 1)]:
            with patch("sys.argv", ["lab.py", "--verify"]), patch("builtins.print"), \
                    patch("labtools.submission.verify_receipt", return_value=errors):
                self.assertEqual(check.main(), expected)

    def test_quiz_cli_dispatch_preserves_progress(self):
        with patch("sys.argv", ["lab.py", "--quiz"]), \
                patch("labtools.quiz.run_quiz", return_value=1) as run:
            self.assertEqual(check.main(), 1)
        run.assert_called_once_with()

    def test_profile_targets_and_quiz_path(self):
        self.assertEqual(quiz.RESULT_PATH, RESULTS/"quiz.json")
        config = json.loads((ROOT/CONFIG_NAME).read_text(encoding="utf-8"))
        targets = [config["assessment_target"]] + [item["target"] for item in config["evidence"]]
        for target in targets:
            module, function = target.split(":", 1)
            self.assertTrue(callable(getattr(importlib.import_module(module), function)), target)
        for name in config["solution_files"] + config["verification_files"]:
            self.assertTrue((ROOT/name).is_file(), name)
