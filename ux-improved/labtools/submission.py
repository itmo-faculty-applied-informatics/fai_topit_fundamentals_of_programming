"""Фиксация и проверка файлов сдачи: python lab.py --verify"""
import argparse
import hashlib
import json
from pathlib import Path
import re
from datetime import datetime, timezone

from .paths import ROOT, CONFIG_NAME, REPORT_NAME, RECEIPT_NAME

RECEIPT = RECEIPT_NAME
VERSION = 1


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def safe_path(root, name):
    """Только относительные пути внутри папки работы, в том числе после resolve."""
    if not isinstance(name, str) or not name or "\\" in name:
        raise ValueError("Неверный относительный путь")
    root = Path(root).resolve()
    if ".." in Path(name).parts or Path(name).is_absolute():
        raise ValueError("Нужен относительный путь без '..': " + name)
    target = root / name
    if not target.resolve().is_relative_to(root):
        raise ValueError("Путь выходит за папку работы: " + name)
    return target


def file_hash(root, name):
    path = safe_path(root, name)
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def solution_hashes(root, config):
    return {name: file_hash(root, name) for name in sorted(config["solution_files"])}


def discover_files(root, patterns):
    names = set()
    for pattern in patterns:
        if Path(pattern).is_absolute() or ".." in Path(pattern).parts:
            raise ValueError("Неверный шаблон файлов")
        for path in Path(root).glob(pattern):
            if path.is_file():
                name = path.relative_to(root).as_posix()
                safe_path(root, name)
                names.add(name)
    return sorted(names)


def create_receipt(root, config, snapshot, report_name=REPORT_NAME,
                   config_name=CONFIG_NAME):
    root = Path(root)
    required = set(config["solution_files"]) | set(config["verification_files"])
    required.update({config_name, report_name})
    patterns = config.get("artifact_patterns", ["*.py"]) + config.get("test_patterns", ["tests/*.py"])
    inventory = discover_files(root, patterns)
    required.update(inventory)
    optional = set(config.get("optional_files", []))
    if RECEIPT in required | optional:
        raise ValueError("Проверочный файл не может хешировать сам себя")
    files = {name: file_hash(root, name) for name in sorted(required | optional)}
    missing = [name for name in required if files[name] is None]
    if missing:
        raise ValueError("Отсутствуют обязательные файлы: " + ", ".join(sorted(missing)))
    payload = {
        "version": VERSION, "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "lab_id": config["lab_id"], "algorithm": "sha256",
        "solutions_hash": digest(solution_hashes(root, config)),
        "files": files, "assessment": snapshot,
        "inventory": {"patterns": patterns, "paths": inventory},
    }
    payload["receipt_hash"] = digest(payload)
    receipt_path = safe_path(root, RECEIPT)
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    receipt_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8")
    return payload


def input_fingerprint(root, config, config_name=CONFIG_NAME):
    """Состояние входов проверки, без ещё не записанного отчёта."""
    names = set(config["solution_files"]) | set(config["verification_files"])
    names.update(config.get("optional_files", []))
    names.add(config_name)
    patterns = config.get("artifact_patterns", ["*.py"]) + config.get("test_patterns", ["tests/*.py"])
    names.update(discover_files(root, patterns))
    return {name: file_hash(root, name) for name in sorted(names)}


def verify_receipt(root=ROOT, name=RECEIPT):
    """Пустой список ошибок означает, что сохранённые байты файлов совпали."""
    try:
        data = json.loads(safe_path(root, name).read_text(encoding="utf-8"))
        if not isinstance(data, dict) or data.get("version") != VERSION:
            return ["Неподдерживаемый формат проверочного файла."]
        checksum = data.pop("receipt_hash", None)
        if data.get("algorithm") != "sha256" or checksum != digest(data):
            return ["Контрольная сумма проверочного файла не совпала."]
        files = data.get("files")
        if not isinstance(files, dict) or not files:
            return ["Список файлов пуст или повреждён."]
        errors = []
        inventory = data["inventory"]
        if discover_files(root, inventory["patterns"]) != inventory["paths"]:
            errors.append("Изменился список файлов программы; пересоздайте отчёт.")
        for path, expected in files.items():
            if expected is not None and (
                    not isinstance(expected, str) or not re.fullmatch("[0-9a-f]{64}", expected)):
                return ["Некорректный SHA-256: " + path]
            if path == name:
                return ["Обнаружена ссылка проверочного файла на себя."]
            if file_hash(root, path) != expected:
                errors.append("Файл изменён, добавлен или удалён: " + path)
        return errors
    except (OSError, ValueError, TypeError, KeyError) as error:
        return ["Невозможно проверить сдачу: " + str(error)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["create", "verify"], nargs="?", default="verify")
    args = parser.parse_args()
    if args.action == "create":
        from .report import generate_report
        generate_report()
        return 0
    errors = verify_receipt()
    if errors:
        for error in errors:
            print(error)
        print("После исправлений пересоздайте отчёт: python lab.py --report")
        return 1
    print("Хеши совпадают: файлы соответствуют сохранённой сдаче.")
    print("Это проверка целостности; результаты тестов пересчитывает python lab.py --grade.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as error:
        print(error)
        raise SystemExit(2)
