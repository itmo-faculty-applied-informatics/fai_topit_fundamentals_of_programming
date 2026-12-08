"""Диалоговая разминка с сохранением попыток: python lab.py --quiz."""
import ast
import builtins
import hashlib
import hmac
import json
import itertools
import tempfile
from pathlib import Path

from .paths import DATA, RESULTS

RESULT_PATH = RESULTS / "quiz.json"
QUESTIONS = json.loads((DATA / "quiz_bank.json").read_text(encoding="utf-8"))
VERSION = 4
ITERATIONS = 120_000


def typed_value(value):
    """Канонический формат: True отличается от 1, список — от кортежа."""
    if type(value) in {list, tuple}:
        return [type(value).__name__, [typed_value(item) for item in value]]
    if type(value) in {str, bool, int, float, type(None)}:
        return [type(value).__name__, value]
    raise ValueError("Используйте число, строку, список, кортеж, True, False или None.")


ERROR_WORDS = {"error", "err", "ошибка"}
SILENT_WORDS = {"", "нет", "ничего", "(нет)", "no output"}


def is_error(answer):
    word = answer.strip()
    exception = getattr(builtins, word, None)
    return word.casefold() in ERROR_WORDS or (
        isinstance(exception, type) and issubclass(exception, BaseException))


def relaxed_value(node):
    """Разрешает незаключённые в кавычки слова; вызовы и операции не выполняет."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.List):
        return [relaxed_value(item) for item in node.elts]
    if isinstance(node, ast.Tuple):
        return tuple(relaxed_value(item) for item in node.elts)
    return ast.literal_eval(node)


def unquote_values(value):
    if isinstance(value, str):
        try:
            return ast.literal_eval(value)
        except (ValueError, SyntaxError):
            return value
    if isinstance(value, list):
        return [unquote_values(item) for item in value]
    if isinstance(value, tuple):
        return tuple(unquote_values(item) for item in value)
    return value


def value_candidates(answer):
    """Значения и мягкие варианты записи; текст ни при каких условиях не исполняется."""
    answer = answer.strip()
    variants = []
    try:
        value = ast.literal_eval(answer)
        variants.append((value, False))
        unquoted = unquote_values(value)
        if typed_value(unquoted) != typed_value(value):
            variants.append((unquoted, True))
    except (ValueError, SyntaxError):
        try:
            value = relaxed_value(ast.parse(answer, mode="eval").body)
            variants.append((value, True))
        except (ValueError, SyntaxError):
            pass
    variants.append((answer, True))
    result, seen = [], set()
    for value, changed in variants:
        normalized = ["value", typed_value(value)]
        key = json.dumps(normalized, ensure_ascii=False)
        if key not in seen:
            result.append((normalized, changed, value))
            seen.add(key)
    return result


def answer_candidates(answer, kind):
    if len(answer) > 8000:
        raise ValueError("Ответ слишком длинный.")
    answer = answer.replace("\r\n", "\n").replace("\r", "\n")
    if is_error(answer):
        yield ["error"], ""
    if answer.strip().casefold() in SILENT_WORDS:
        yield ["silent"], ""
    if kind == "output" and "\n" in answer:
        lines = answer.split("\n")
        options = []
        for line in lines[:-1]:
            variants = [(line.strip(), False)]
            try:
                text = ast.literal_eval(line.strip())
                if isinstance(text, str) and text != line.strip():
                    variants.append((text, True))
            except (ValueError, SyntaxError):
                pass
            options.append(variants)
        for prefix in itertools.islice(itertools.product(*options), 64):
            printed = [item[0] for item in prefix]
            for normalized, changed, value in value_candidates(lines[-1]):
                hint = ""
                if changed or any(item[1] for item in prefix):
                    hint = ("Запись как у Python:\n" + "\n".join(printed + [repr(value)]) +
                            "\nСтроковое значение пишется в '...' или \"...\"; "
                            "print выводит текст без внешних кавычек.")
                yield ["output", printed, normalized[1]], hint
        return
    if kind == "output" and not (is_error(answer) or answer.strip().casefold() in SILENT_WORDS):
        raise ValueError("Введите вывод и значение отдельными строками.")
    for normalized, changed, value in value_candidates(answer):
        hint = ""
        if changed:
            hint = (f"Запись как у Python: {value!r}. Строки заключают в '...' или \"...\"; "
                    "сами символы кавычек тоже могут быть содержимым строки.")
        yield normalized, hint
        if isinstance(value, str) and is_error(value):
            yield ["error"], "Для ошибки достаточно error без кавычек."


def normalize(answer, kind):
    return next(answer_candidates(answer, kind))[0]


def digest_normalized(normalized, salt):
    canonical = json.dumps(normalized, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.pbkdf2_hmac("sha256", canonical, bytes.fromhex(salt), ITERATIONS).hex()


def answer_digest(answer, kind, salt):
    return digest_normalized(normalize(answer, kind), salt)


def check_answer(answer, question):
    """Возвращает результат и необязательную подсказку о записи Python."""
    try:
        for normalized, hint in answer_candidates(answer, question["kind"]):
            if hmac.compare_digest(digest_normalized(normalized, question["salt"]), question["digest"]):
                return True, hint
    except (ValueError, SyntaxError, TypeError, RecursionError):
        pass
    return False, ""


def answer_matches(answer, question):
    return check_answer(answer, question)[0]


def check_unmatched_format(answer, kind):
    """Не превращает опечатку в синтаксисе списка или выражение в неверную попытку."""
    if kind == "output":
        answer = answer.split("\n")[-1]
    answer = answer.strip()
    if not answer or is_error(answer):
        return
    try:
        node = ast.parse(answer, mode="eval").body
    except SyntaxError:
        if answer.startswith(("[", "(", "{")):
            raise ValueError("Проверьте скобки и запятые; кавычки у строк необязательны.")
        return
    if isinstance(node, (ast.Call, ast.BinOp, ast.Attribute, ast.Subscript, ast.Lambda)):
        raise ValueError("Введите готовый результат, а не выражение для вычисления.")


def save_result(answers, path=RESULT_PATH, questions=None):
    questions = QUESTIONS if questions is None else questions
    completed = len(answers) == len(questions) and all(a["done"] for a in answers)
    data = {"version": VERSION, "completed": completed, "answers": answers}
    text = json.dumps(data, ensure_ascii=False, indent=2)
    if not isinstance(path, Path):
        path.write_text(text, encoding="utf-8")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                         dir=path.parent, prefix=path.name + ".",
                                         suffix=".tmp", delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(text)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def read_result(path=RESULT_PATH, questions=None):
    """Читает прогресс; версия 2 обновляется без потери первых ответов."""
    questions = QUESTIONS if questions is None else questions
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] not in {2, 3, VERSION}:
        raise ValueError("Неизвестная версия результата разминки.")
    legacy = data["version"] == 2
    answers = data.get("answers")
    if not isinstance(answers, list) or len(answers) > len(questions):
        raise ValueError("Неверный список результатов.")
    original_completed = len(answers) == len(questions) and all(
        isinstance(a, dict) and a.get("done") is True for a in answers)
    if type(data.get("completed")) is not bool or data["completed"] != original_completed:
        raise ValueError("Неверная отметка завершения.")
    migrated = []
    for index, record in enumerate(answers):
        if not isinstance(record, dict) or record.get("id") != questions[index]["id"]:
            raise ValueError("Неверный порядок вопросов.")
        attempts = record.get("attempts")
        if type(attempts) is not int or attempts < 0 or (legacy and attempts > 3):
            raise ValueError("Неверное число попыток.")
        if any(type(record.get(key)) is not bool for key in ("first_correct", "done", "correct")):
            raise ValueError("Неверный формат отметок.")
        if record["first_correct"] and not (record["correct"] and record["done"] and attempts == 1):
            raise ValueError("Неверная отметка первой попытки.")
        if record["correct"] and (not record["done"] or attempts == 0):
            raise ValueError("Неверная отметка ответа.")
        if record["correct"] and attempts == 1 and not record["first_correct"]:
            raise ValueError("Неверная отметка первой попытки.")
        if legacy:
            if not record["done"] and (index != len(answers)-1 or attempts >= 3):
                raise ValueError("Неверное состояние прежнего результата.")
            # На третьей ошибке прежняя версия автоматически закрывала вопрос.
            exhausted = record["done"] and not record["correct"] and attempts == 3
            skipped = record["done"] and not record["correct"] and not exhausted
            updated = dict(record, done=record["done"] and not exhausted, skipped=skipped)
        else:
            if type(record.get("skipped")) is not bool:
                raise ValueError("Не указана отметка пропуска.")
            if record["correct"] and record["skipped"]:
                raise ValueError("Правильный ответ не может быть пропуском.")
            if record["done"] != (record["correct"] or record["skipped"]):
                raise ValueError("Неверное состояние вопроса.")
            updated = dict(record)
        pending = updated.get("pending_lines", [])
        expected_lines = questions[index].get("output_lines", 2) if questions[index]["kind"] == "output" else 1
        if (not isinstance(pending, list) or any(not isinstance(line, str) for line in pending)
                or len(pending) >= expected_lines or (updated["done"] and pending)):
            raise ValueError("Повреждён незаконченный многострочный ответ.")
        updated["pending_lines"] = pending
        migrated.append(updated)
    completed = len(migrated) == len(questions) and all(a["done"] for a in migrated)
    return {"version": VERSION, "completed": completed, "answers": migrated}


def load_result(path=RESULT_PATH):
    try:
        return read_result(path)
    except (OSError, ValueError, KeyError, TypeError):
        return None


def show_context(question, output):
    """Отделяет подготовку блока от истории команд интерактивной сессии."""
    output("\nБлок " + question.get("block", question["id"][0]) + ": " +
           question.get("block_title", "Интерактивная сессия"))
    setup = question.get("setup", question.get("context", ""))
    if setup.strip():
        output("Подготовка: выполнена один раз в начале блока.")
        output(setup)
    else:
        output("Новый независимый блок: предыдущие переменные не используются.")
    history = question.get("history", [])
    if history:
        output("Ранее в этом блоке уже рассмотрены команды (их результаты скрыты):")
        for item in history:
            output(">>> " + item["prompt"])
        output("После исключения сессия продолжается со следующей команды.")


def run_quiz(input_fn=input, output=print, path=RESULT_PATH, questions=None):
    questions = QUESTIONS if questions is None else questions
    if not questions:
        output("В разминке нет вопросов.")
        return 2
    try:
        state = read_result(path, questions)
        answers = state["answers"]
    except FileNotFoundError:
        answers = []
    except (OSError, ValueError, KeyError, TypeError) as error:
        output("Результат нельзя прочитать: " + str(error))
        output("Файл не изменён. Передайте его преподавателю для восстановления.")
        return 2
    save_result(answers, path, questions)
    output(f"Разминка: {len(questions)} вопросов. Число попыток не ограничено.")
    output("Это отдельные команды интерактивной сессии Python, а не единый скрипт.")
    output("После исключения переходим к следующей команде; повтор ответа не выполняет код заново.")
    output("Значения: как в Python, например [4, 9], (2, 5), True.")
    output("Если будет ошибка: error (также подходят ERROR, err и ошибка).")
    output("Если вывода нет — просто Enter. Текст и значение вводите отдельными строками.")
    output("Кавычки у строк необязательны: ответ принимается, а запись Python подсказывается отдельно.")
    output("Команды: помощь, контекст, пропуск, выход. Ответ по пропуску не показывается.")
    output("В оценку входит только первая попытка по существу; ошибка формата не считается попыткой.")
    output("Прогресс сохраняется; перезапуск продолжает его, а не обнуляет попытки.")
    last_presented = None
    last_block = None
    for index, question in enumerate(questions):
        if index < len(answers) and answers[index]["done"]:
            continue
        block = question.get("block", question["id"][0])
        if last_block != block or last_presented is None or index != last_presented + 1:
            show_context(question, output)
        output(f"\nВопрос {index + 1}/{len(questions)} [{question['id']}]")
        output(">>> " + question["prompt"])
        if index == len(answers):
            answers.append({"id": question["id"], "attempts": 0, "first_correct": False,
                            "correct": False, "done": False, "skipped": False, "pending_lines": []})
        record = answers[index]
        if record["attempts"]:
            output(f"Ранее дано ответов на этот вопрос: {record['attempts']}. Можно продолжать.")
        line_count = question.get("output_lines", 2) if question["kind"] == "output" else 1
        if line_count > 1:
            output(f"Строк в ответе: {line_count}. Сначала напечатанный текст, затем возвращаемое значение.")
        while not record["done"]:
            pending = record.setdefault("pending_lines", [])
            prompt = f"Строка {len(pending) + 1}/{line_count}: " if line_count > 1 else "Ваш ответ: "
            try:
                answer = input_fn(prompt)
            except (EOFError, KeyboardInterrupt):
                answer = "выход"
            command = answer.strip().casefold()
            if command in {"выход", "exit", "quit"}:
                save_result(answers, path, questions)
                output("\nПрогресс сохранён. Следующий запуск продолжит этот вопрос.")
                return 1
            if command in {"помощь", "help", "?"}:
                output("Ошибка: error. Нет вывода: Enter. Несколько строк вывода вводите по одной.")
                output("Кавычки необязательны. Для строк Python использует '...' или \"...\"; символы кавычек тоже могут быть частью строки.")
                output("Пропуск закрывает вопрос без балла. Контекст повторяет историю блока.")
                output("Повтор ответа не сдвигает итератор. Попыток сколько угодно; оценивается первая.")
                continue
            if command in {"контекст", "context"}:
                show_context(question, output)
                output("Текущая команда: >>> " + question["prompt"])
                continue
            if command in {"пропуск", "skip"}:
                record["done"] = True
                record["skipped"] = True
                record["pending_lines"] = []
                output("Вопрос пропущен. Ответ не раскрывается.")
            else:
                if line_count > 1 and not (not pending and is_error(answer)):
                    pending.append(answer)
                    if len(pending) < line_count:
                        save_result(answers, path, questions)
                        continue
                    response = "\n".join(pending)
                else:
                    response = answer
                record["pending_lines"] = []
                correct, hint = check_answer(response, question)
                if not correct:
                    try:
                        check_unmatched_format(response, question["kind"])
                    except (ValueError, SyntaxError, TypeError, RecursionError) as error:
                        output("Формат ответа: " + str(error))
                        output("Попытка не засчитана. Можно исправить ввод.")
                        save_result(answers, path, questions)
                        continue
                record["attempts"] += 1
                record["correct"] = correct
                if record["attempts"] == 1:
                    record["first_correct"] = correct
                if correct:
                    record["done"] = True
                    output("Верно.")
                    if hint:
                        output(hint)
                else:
                    output("Неверно. Попробуйте ещё раз; ограничения попыток нет.")
            save_result(answers, path, questions)
        last_presented, last_block = index, block
    count = sum(a["first_correct"] for a in answers)
    output(f"\nС первой попытки: {count}/{len(questions)}; баллы: {count / len(questions):.2f}/1.")
    output("Разминка завершена. Итоговая оценка: python lab.py --grade")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(run_quiz())
    except OSError as error:
        print(f"Не удалось сохранить результат: {error}")
        raise SystemExit(2)
