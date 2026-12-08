"""Проверка лабораторной: python lab.py открывает меню."""
import argparse
import sys
import unittest

from .assessment import GROUPS, TEST_TARGETS
from .paths import CONFIG_NAME, REPORT_NAME


def run_tests(group=None):
    groups = [group] if group else list(GROUPS)
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for item in groups:
        try:
            suite.addTest(loader.loadTestsFromName(TEST_TARGETS[item]))
        except Exception as error:
            print(f"Проверка {item} не запущена: {type(error).__name__}: {error}")
            print("Исправьте указанную ошибку в файле и повторите запуск.")
            return 2
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        print("\nNotImplementedError: допишите заготовку.")
        print("FAIL: результат не совпал с ожидаемым. ERROR: код вызвал исключение.")
        print("Читайте последнюю строку traceback и строку вашего файла над ней.")
    return 0 if result.wasSuccessful() else 1


def menu():
    while True:
        print("\n1 — разминка в диалоге\n2 — тесты q1–q9\n3 — оценка\n4 — отчёт и хеши сдачи\n5 — проверить хеши\n0 — выход")
        try:
            choice = input("Выберите действие: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nВыход.")
            return 0
        if choice == "0":
            return 0
        try:
            menu_action(choice)
        except (OSError, ValueError, KeyError, ImportError, SyntaxError, EOFError) as error:
            print(f"Действие не завершено: {type(error).__name__}: {error}")
            print("Данные не сброшены. Исправьте причину и повторите действие.")
        except KeyboardInterrupt:
            print("\nДействие прервано; возврат в меню.")


def menu_action(choice):
    if choice == "1":
        from .quiz import run_quiz
        run_quiz()
    elif choice == "2":
        run_tests()
    elif choice == "3":
        from .grade import report
        report()
    elif choice == "4":
        from .report import generate_report
        generate_report(interactive=True)
    elif choice == "5":
        from .submission import verify_receipt
        errors = verify_receipt()
        print("\n".join(errors) if errors else "Хеши совпадают.")
    else:
        print("Введите 0, 1, 2, 3, 4 или 5.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("-q", choices=GROUPS, help="проверить одну группу")
    mode.add_argument("--test", action="store_true", help="проверить все обязательные задания")
    mode.add_argument("--list", action="store_true", help="показать группы")
    mode.add_argument("--wwpd", "--quiz", action="store_true", help="разминка в диалоге")
    mode.add_argument("--grade", action="store_true", help="рассчитать оценку")
    mode.add_argument("--report", action="store_true", help="создать отчёт и хеши")
    mode.add_argument("--verify", action="store_true", help="проверить хеши сдачи")
    parser.add_argument("--student", help="ФИО для отчёта")
    parser.add_argument("--group", help="учебная группа")
    parser.add_argument("--config", default=CONFIG_NAME, help="профиль отчёта")
    parser.add_argument("--output", default=REPORT_NAME, help="файл отчёта Markdown")
    parser.add_argument("--non-interactive", action="store_true", help="не запрашивать ФИО и группу")
    args = parser.parse_args()
    if not args.report and (args.student is not None or args.group is not None or
                            args.config != CONFIG_NAME or args.output != REPORT_NAME or args.non_interactive):
        parser.error("--student, --group, --config, --output и --non-interactive используются с --report")
    if args.report:
        from .report import generate_report
        generate_report(config_name=args.config, output=args.output,
                        student=args.student, group=args.group,
                        interactive=not args.non_interactive and sys.stdin.isatty())
        return 0
    if args.verify:
        from .submission import verify_receipt
        errors = verify_receipt()
        for error in errors:
            print(error)
        if not errors:
            print("Хеши совпадают.")
        return 1 if errors else 0
    if args.list:
        for key, title in GROUPS.items():
            print(f"{key}: {title}")
        return 0
    if args.wwpd:
        from .quiz import run_quiz
        return run_quiz()
    if args.grade:
        from .grade import report
        report()
        return 0
    if args.q or args.test:
        return run_tests(args.q)
    return menu()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, ImportError, EOFError) as error:
        print(f"Действие не завершено: {type(error).__name__}: {error}")
        raise SystemExit(2)
