"""Локальная оценка из 12 баллов: python lab.py --grade."""
import argparse
import io
import unittest

from .quiz import QUESTIONS, load_result

from .assessment import WEIGHTS, TEST_TARGETS


class ScoringResult(unittest.TextTestResult):
    """Один метод теста считается пройденным, если пройдены все его subTest."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.passed = set()

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.add(test.id())


def grade_group(group):
    loader = unittest.TestLoader()
    try:
        suite = loader.loadTestsFromName(TEST_TARGETS[group])
    except Exception as error:
        return {"passed": 0, "total": 0, "points": 0.0,
                "problem": f"Не удалось загрузить тесты: {type(error).__name__}: {error}"}
    total = suite.countTestCases()
    if loader.errors or total == 0:
        return {"passed": 0, "total": 0, "points": 0.0,
                "problem": "Тесты не загрузились. Запустите python lab.py -q " + group}
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=0,
                                    resultclass=ScoringResult).run(suite)
    passed = len(result.passed)
    return {"passed": passed, "total": total,
            "points": WEIGHTS[group] * passed / total, "problem": ""}


def mark_for(points):
    """Пятибалльная шкала по неокруглённой сумме."""
    if points >= 10:
        return 5
    if points >= 8:
        return 4
    if points >= 6:
        return 3
    return 2


def collect_results():
    """Структурированный результат для консоли, отчёта и файла сдачи."""
    groups = {}
    total = 0.0
    for key, maximum in WEIGHTS.items():
        item = dict(grade_group(key), maximum=maximum)
        groups[key] = item
        total += item["points"]
    quiz_result = load_result()
    correct = sum(a["first_correct"] for a in quiz_result["answers"]) if quiz_result else 0
    quiz_points = correct / len(QUESTIONS)
    total += quiz_points
    return {"groups": groups, "quiz_correct": correct, "quiz_total": len(QUESTIONS),
            "quiz_points": quiz_points, "quiz_present": quiz_result is not None,
            "quiz_completed": bool(quiz_result and quiz_result["completed"]),
            "total": total, "maximum": 12, "mark": mark_for(total)}


def report(output=print):
    snapshot = collect_results()
    output("Предварительная локальная оценка")
    for key, item in snapshot["groups"].items():
        output(f"{key}: {item['passed']}/{item['total']} тестов; "
               f"{item['points']:.2f}/{item['maximum']} баллов")
        if item["problem"]:
            output(item["problem"])
    output(f"Разминка: {snapshot['quiz_correct']}/{snapshot['quiz_total']} первых ответов; "
           f"{snapshot['quiz_points']:.2f}/1 балла")
    if not snapshot["quiz_present"]:
        output("Результат разминки отсутствует или повреждён. Запустите python lab.py --quiz.")
    elif not snapshot["quiz_completed"]:
        output("Разминка не закончена; неотвеченные вопросы учтены как неверные.")
    output(f"Итого: {snapshot['total']:.2f}/12 баллов. Оценка: {snapshot['mark']}/5.")
    output("Границы: 10–12 = 5; 8–<10 = 4; 6–<8 = 3; меньше 6 = 2.")
    output("Проверены все группы q1–q9. Отчёт и ограничения реализации проверяет преподаватель.")
    output("Для сдачи: python lab.py --report; для сверки файлов: python lab.py --verify.")
    return snapshot["total"]


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    report()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
