"""Проверки генератора и хешей на временных файлах; решения студента не нужны."""
import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

from labtools import report
from labtools import submission


def snapshot():
    return {"groups": {"exercise": {"passed": 1, "total": 1, "points": 11,
                                   "maximum": 11, "problem": ""}},
            "quiz_correct": 0, "quiz_total": 16, "quiz_points": 0,
            "total": 11, "maximum": 12, "mark": 5}


class SubmissionTools(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        (self.root/"data").mkdir()
        (self.root/"results").mkdir()
        self.config = {
            "lab_id": "other_lab", "title": "Другой отчёт",
            "solution_files": ["answer.py"], "verification_files": ["helper.py"],
            "optional_files": ["results/student.json", "results/quiz.json"],
            "test_patterns": [], "student_file": "results/student.json",
            "assessment_target": "report_fixture:collect",
            "evidence": [{"title": "Измерение", "target": "report_fixture:measure"}],
        }
        (self.root/"answer.py").write_text("value = 1\n", encoding="utf-8")
        (self.root/"helper.py").write_text("# fixture\n", encoding="utf-8")
        (self.root/"data/report.json").write_text(json.dumps(self.config), encoding="utf-8")
        self.module = types.SimpleNamespace(collect=snapshot, measure=lambda: {"result": 42})
        self.patch = patch.dict(sys.modules, {"report_fixture": self.module})
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.temporary.cleanup()

    def generate(self, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()):
            return report.generate_report(self.root, **kwargs)

    def test_generate_and_verify(self):
        receipt = self.generate(student="Иван", group="Группа|1")
        self.assertEqual(submission.verify_receipt(self.root), [])
        self.assertEqual(receipt["lab_id"], "other_lab")
        text = (self.root/"results/REPORT.md").read_text(encoding="utf-8")
        self.assertIn("Иван", text)
        self.assertIn(r"Группа\|1", text)
        self.assertIn('"result": 42', text)
        self.assertEqual(receipt["solutions_hash"],
                         submission.digest(submission.solution_hashes(self.root, self.config)))
        self.assertIsNone(receipt["files"]["results/quiz.json"])

    def test_changed_and_deleted_files(self):
        self.generate()
        (self.root/"answer.py").write_text("value = 2\n", encoding="utf-8")
        self.assertTrue(any("answer.py" in e for e in submission.verify_receipt(self.root)))
        (self.root/"helper.py").unlink()
        self.assertTrue(any("helper.py" in e for e in submission.verify_receipt(self.root)))

    def test_optional_result_appeared(self):
        self.generate()
        (self.root/"results/quiz.json").write_text("{}", encoding="utf-8")
        self.assertTrue(any("results/quiz.json" in e for e in submission.verify_receipt(self.root)))

    def test_new_program_file(self):
        self.generate()
        (self.root/"extra_helper.py").write_text("value = 1", encoding="utf-8")
        self.assertTrue(any("список" in e for e in submission.verify_receipt(self.root)))

    @unittest.skipUnless(shutil.which("git"), "Git не установлен")
    def test_git_commit_and_clone_preserve_hashes(self):
        (self.root/".gitattributes").write_bytes(b"* -text\n")
        (self.root/"answer.py").write_bytes(b"value = 1\r\n# mixed line endings\n")
        self.generate()
        def git(*args, cwd=None):
            return subprocess.run(["git", "-c", "core.autocrlf=true", "-c",
                                   "core.hooksPath="+str(self.root/"no-hooks"), *args],
                                  cwd=cwd, capture_output=True, check=True)
        git("init", "--quiet", str(self.root))
        git("add", ".", cwd=self.root)
        git("-c", "user.name=Test Student", "-c", "user.email=student@example.invalid",
            "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "Test receipt",
            cwd=self.root)
        with tempfile.TemporaryDirectory() as parent:
            clone = Path(parent)/"clone"
            git("clone", "--quiet", "--no-hardlinks", str(self.root), str(clone))
            self.assertEqual(submission.verify_receipt(clone), [])

    def test_receipt_tamper(self):
        self.generate()
        path = self.root/"results/submission.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["assessment"]["total"] = 12
        path.write_text(json.dumps(data), encoding="utf-8")
        self.assertTrue(submission.verify_receipt(self.root))

    def test_notes_survive_regeneration(self):
        self.generate()
        path = self.root/"results/REPORT.md"
        text = path.read_text(encoding="utf-8")
        text = text.replace("[Заполните 1–3 предложения]", "Мой вывод", 1)
        path.write_text(text, encoding="utf-8")
        self.assertTrue(submission.verify_receipt(self.root))
        self.generate()
        self.assertEqual(report.load_notes(path)["reflection"], "Мой вывод")
        self.assertEqual(submission.verify_receipt(self.root), [])

    def test_broken_note_markers_do_not_erase_report(self):
        self.generate()
        path = self.root/"results/REPORT.md"
        broken = path.read_text(encoding="utf-8").replace("<!-- student:fixed_case:end -->", "")
        path.write_text(broken, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "метки"):
            self.generate()
        self.assertEqual(path.read_text(encoding="utf-8"), broken)

    def test_invalid_student_data(self):
        for data in ([], {"name": 42}, {"group": None}):
            (self.root/"results/student.json").write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "results/student.json"):
                self.generate()

    def test_manual_report_archived(self):
        path = self.root/"results/REPORT.md"
        path.write_text("Личный ручной отчёт", encoding="utf-8")
        self.generate()
        self.assertEqual((self.root/"results/REPORT.manual.md").read_text(encoding="utf-8"),
                         "Личный ручной отчёт")

    def test_error_in_evidence_is_reported(self):
        def broken():
            raise ValueError("Сценарий сломан")
        self.module.measure = broken
        self.generate()
        text = (self.root/"results/REPORT.md").read_text(encoding="utf-8")
        self.assertIn("ValueError: Сценарий сломан", text)
        self.assertEqual(submission.verify_receipt(self.root), [])

    def test_change_during_assessment_is_rejected(self):
        def modified():
            (self.root/"answer.py").write_text("changed while testing", encoding="utf-8")
            return snapshot()
        self.module.collect = modified
        with self.assertRaisesRegex(ValueError, "изменились"):
            self.generate()
        self.assertFalse((self.root/"results/submission.json").exists())

    def test_relocatable(self):
        self.generate()
        with tempfile.TemporaryDirectory() as parent:
            clone = Path(parent)/"clone"
            shutil.copytree(self.root, clone)
            self.assertEqual(submission.verify_receipt(clone), [])

    def test_path_escape_and_protected_output(self):
        for name in ["../other", "/outside", "tests\\other.py"]:
            with self.assertRaises(ValueError):
                submission.safe_path(self.root, name)
        for output in ["answer.py", "helper.py", "results/submission.json", "../REPORT.md"]:
            with self.assertRaises(ValueError):
                self.generate(output=output)

    def test_no_self_hash(self):
        self.generate()
        self.config["verification_files"].append("results/submission.json")
        with self.assertRaises(ValueError):
            submission.create_receipt(self.root, self.config, snapshot())

    def test_missing_required_file(self):
        (self.root/"answer.py").unlink()
        (self.root/"results/REPORT.md").write_text("report", encoding="utf-8")
        with self.assertRaises(ValueError):
            submission.create_receipt(self.root, self.config, snapshot())

    def test_fences(self):
        text = chr(96)*3 + "\nопасный вывод\n" + chr(96)*3
        block = report.fenced(text)
        self.assertTrue(block.startswith(chr(96)*4))
