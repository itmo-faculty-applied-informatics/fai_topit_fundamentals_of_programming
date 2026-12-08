"""Генератор Markdown-отчёта и проверочного файла: python lab.py --report"""
import argparse
import contextlib
from datetime import datetime, timedelta, timezone
import importlib
import io
import json
from pathlib import Path
import platform
import re

from .submission import ROOT, create_receipt, digest, input_fingerprint, safe_path, solution_hashes

from .paths import CONFIG_NAME, REPORT_NAME, RECEIPT_NAME

NOTE_FIELDS = {
    "reflection": "Что вы поняли при выполнении работы?",
    "fixed_case": "Какую ошибку вы исправили? Укажите вход и причину.",
}


def jsonable(value):
    """Вывод результатов без адресов объектов в памяти."""
    if isinstance(value, dict):
        return {str(key): jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(item) for item in value]
    if type(value) in {str, int, float, bool, type(None)}:
        return value
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, set):
        return sorted((jsonable(item) for item in value), key=repr)
    describe = getattr(value, "describe", None)
    if callable(describe):
        return {"type": type(value).__name__, "description": describe(),
                "created_at": jsonable(getattr(value, "created_at", None))}
    return {"type": type(value).__name__}


def run_evidence(spec):
    capture = io.StringIO()
    try:
        with contextlib.redirect_stdout(capture):
            module_name, attribute = spec["target"].split(":", 1)
            action = getattr(importlib.import_module(module_name), attribute)
            value = action(*spec.get("args", []), **spec.get("kwargs", {}))
        return {"status": "ok", "value": jsonable(value), "stdout": capture.getvalue()}
    except Exception as error:
        return {"status": "error", "error": type(error).__name__ + ": " + str(error)}


def load_notes(path):
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    notes = {}
    if "<!-- student:" in text:
        for key in NOTE_FIELDS:
            for suffix in ("start", "end"):
                marker = f"<!-- student:{key}:{suffix} -->"
                if text.count(marker) != 1:
                    raise ValueError("Повреждены метки выводов в отчёте. Восстановите их перед генерацией.")
    for key in NOTE_FIELDS:
        match = re.search(r"<!-- student:" + key + r":start -->\n(.*?)\n<!-- student:" +
                          key + r":end -->", text, re.S)
        if match:
            notes[key] = match.group(1)
    return notes


def markdown_cell(value):
    return str(value).replace("|", r"\|").replace("\n", " ")


def fenced(text, language="text"):
    fence = chr(96) * max(3, max((len(m.group()) + 1 for m in
                                 re.finditer(chr(96) + r"+", text)), default=3))
    return f"{fence}{language}\n{text.rstrip()}\n{fence}"


def generate_report(root=ROOT, config_name=CONFIG_NAME,
                    student=None, group=None, output=REPORT_NAME, interactive=False):
    root = Path(root).resolve()
    config = json.loads(safe_path(root, config_name).read_text(encoding="utf-8"))
    report_path = safe_path(root, output)
    if report_path.suffix.lower() != ".md":
        raise ValueError("Отчёт должен иметь расширение .md")
    protected = set(config["solution_files"]) | set(config["verification_files"])
    protected.update({RECEIPT_NAME, config_name, config.get("student_file", "results/student.json")})
    if output in protected:
        raise ValueError("Отчёт не может заменить решение или служебный файл")
    identity_path = safe_path(root, config.get("student_file", "results/student.json"))
    identity = json.loads(identity_path.read_text(encoding="utf-8")) if identity_path.exists() else {}
    if not isinstance(identity, dict) or any(
            key in identity and not isinstance(identity[key], str) for key in ("name", "group")):
        raise ValueError(f"{identity_path.relative_to(root).as_posix()} должен содержать объект с текстовыми полями name и group.")
    if student is not None:
        identity["name"] = student
    if group is not None:
        identity["group"] = group
    if interactive:
        for key, prompt in (("name", "ФИО: "), ("group", "Группа: ")):
            if not identity.get(key):
                identity[key] = input(prompt).strip()
    notes = load_notes(report_path)
    if report_path.exists() and not notes:
        backup = report_path.with_name(report_path.stem + ".manual" + report_path.suffix)
        if backup.exists():
            raise ValueError("Есть ручной отчёт и его архив. Выберите другой --output.")
        backup.write_bytes(report_path.read_bytes())
    identity_path.parent.mkdir(parents=True, exist_ok=True)
    identity_path.write_text(json.dumps(identity, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
    inputs_before = input_fingerprint(root, config, config_name)
    module_name, attribute = config["assessment_target"].split(":", 1)
    with contextlib.redirect_stdout(io.StringIO()):
        snapshot = getattr(importlib.import_module(module_name), attribute)()
    evidence = [(spec["title"], run_evidence(spec)) for spec in config.get("evidence", [])]
    if input_fingerprint(root, config, config_name) != inputs_before:
        raise ValueError("Файлы изменились во время проверки. Повторите запуск отчёта.")
    hashes = solution_hashes(root, config)
    offset = timezone(timedelta(hours=config.get("utc_offset_hours", 3)))
    now = datetime.now(offset)
    lines = [f"# {config['title']}", "",
             f"**Автор:** {markdown_cell(identity.get('name') or '[заполните ФИО]')}",
             f"**Группа:** {markdown_cell(identity.get('group') or '[заполните группу]')}",
             f"**Сформировано:** {now.isoformat(timespec='seconds')}",
             f"**Python:** {platform.python_version()}",
             f"**SHA-256 решений:** {digest(hashes)}", "",
             "Отчёт сформирован программой из текущих файлов. Ошибки заготовок показаны как ошибки, "
             "а не как выполненные задания.", "", "## Проверка кода", "",
             "| Группа | Пройдено | Баллы |", "| --- | --- | --- |"]
    for key, item in snapshot["groups"].items():
        lines.append(f"| {markdown_cell(key)} | {item['passed']}/{item['total']} | "
                     f"{item['points']:.2f}/{item['maximum']} |")
    for key, item in snapshot["groups"].items():
        if item.get("problem"):
            lines.append(f"\nДиагностика {key}: {markdown_cell(item['problem'])}\n")
    lines += ["", f"Разминка: {snapshot['quiz_correct']}/{snapshot['quiz_total']} первых ответов; "
              f"{snapshot['quiz_points']:.2f}/1.",
              f"Итого: **{snapshot['total']:.2f}/{snapshot.get('maximum', 12)}**, предварительная оценка "
              f"**{snapshot['mark']}/5**.", ""]
    if not snapshot.get("quiz_present", True):
        lines += ["Результат разминки отсутствует или повреждён; баллы за неё пока не начислены.", ""]
    elif not snapshot.get("quiz_completed", True):
        lines += ["Разминка ещё не завершена; неотвеченные вопросы пока дают 0 баллов.", ""]
    for title, result in evidence:
        lines += ["## " + title, ""]
        if result["status"] == "error":
            lines += [fenced(result["error"]), ""]
        else:
            lines += [fenced(json.dumps(result["value"], ensure_ascii=False, indent=2), "json"), ""]
            if result.get("stdout"):
                lines += ["Вывод программы:", fenced(result["stdout"]), ""]
    if config.get("diagram"):
        lines += ["## Схема интерфейсов задания", "", fenced(config["diagram"], "mermaid"), "",
                  "Это схема связей из условий; она не доказывает корректность реализации.", ""]
    lines += ["## Два коротких вывода студента", ""]
    for key, prompt in NOTE_FIELDS.items():
        lines += [prompt, "", f"<!-- student:{key}:start -->",
                  notes.get(key, "[Заполните 1–3 предложения]"),
                  f"<!-- student:{key}:end -->", ""]
    lines += ["## Хеши файлов решений", "", "| Файл | SHA-256 |", "| --- | --- |"]
    lines += [f"| {markdown_cell(name)} | {value or 'файл отсутствует'} |"
              for name, value in hashes.items()]
    lines += ["", "Проверка после клонирования: python lab.py --verify.",
              "Хеши фиксируют байты файлов. Преподаватель повторно запускает тесты.",
              "После изменения отчёта или решений снова выполните python lab.py --report.", ""]
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8", newline="")
    receipt = create_receipt(root, config, snapshot, output, config_name)
    print(f"Созданы {output} и {RECEIPT_NAME}.")
    print("SHA-256 решений:", receipt["solutions_hash"])
    print("Два вывода внутри отчёта сохранятся при следующей генерации.")
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=CONFIG_NAME)
    parser.add_argument("--output", default=REPORT_NAME)
    parser.add_argument("--student", help="ФИО для отчёта")
    parser.add_argument("--group", help="учебная группа")
    parser.add_argument("--non-interactive", action="store_true")
    args = parser.parse_args()
    import sys
    generate_report(config_name=args.config, student=args.student, group=args.group,
                    output=args.output, interactive=not args.non_interactive and sys.stdin.isatty())
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, ImportError, EOFError) as error:
        print("Не удалось завершить подготовку сдачи:", error)
        raise SystemExit(2)
