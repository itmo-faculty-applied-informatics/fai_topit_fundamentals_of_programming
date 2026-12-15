import json
import logging
import shlex
import tracemalloc
from datetime import date
from pathlib import Path
from .models import Student, Laboratory
from .exceptions import CourseError, ValidationError
from . import storage
from .diagnostics import logged, memory, profile

HELP = '''help | exit | save
student add ID "Имя Фамилия" GROUP
student list [name|group|id] | student show ID | student search QUERY
student activate ID | student deactivate ID
lab add ID "Название" MAX YYYY-MM-DD TAG1,TAG2 ["Описание"]
lab list | lab show ID | lab search QUERY
submit STUDENT LAB SCORE ["Комментарий"]
submission accept STUDENT LAB ATTEMPT
submission reject STUDENT LAB ATTEMPT ["Комментарий"]
history STUDENT
report student ID | report group | report lab ID | report missing
top N
import students PATH | import submissions PATH
export json PATH | export csv PATH
snapshot create | snapshot restore | undo
memory | memory profile'''


def show(value):
    if isinstance(value, list):
        if not value:
            print('Нет данных')
        for row in value:
            show(row)
    elif isinstance(value, dict):
        print(json.dumps(value, ensure_ascii=False))
    elif value is not None:
        print(value)


class CLI:
    def __init__(self, course, path):
        self.course, self.path = course, Path(path)
        self.undo_stack = []
        self.manual_snapshot = None

    def change(self, operation):
        before = self.course.snapshot()
        with self.course.transaction():
            result = operation()
        if storage.to_dict(before) != storage.to_dict(self.course):
            self.undo_stack.append(before)
        return result

    @logged
    def execute(self, line):
        args = shlex.split(line)
        c = self.course
        match args:
            case []:
                return
            case ['help']:
                print(HELP)
            case ['exit'] | ['save']:
                storage.save(c, self.path)
                print('Данные сохранены.')
                return args[0] == 'exit'
            case ['student', 'add', ident, name, group]:
                self.change(lambda: c.add_student(Student(ident, name, group)))
                print(f'Студент {ident} добавлен.')
            case ['student', 'list'] | ['student', 'list', _]:
                show(c.list_students(args[2] if len(args) == 3 else 'name'))
            case ['student', 'show', ident]:
                show(c.get_student(ident))
            case ['student', 'search', query]:
                show(c.search_students(query))
            case ['student', ('activate' | 'deactivate') as action, ident]:
                self.change(lambda: c.set_active(ident, action == 'activate'))
                print('Статус изменен.')
            case ['lab', 'add', ident, title, maximum, deadline, tags, *description] if len(description) <= 1:
                self.change(lambda: c.add_lab(Laboratory(ident, title, float(maximum), date.fromisoformat(deadline),
                                                         set(tags.split(',')) if tags else set(), ' '.join(description))))
                print(f'Лабораторная работа {ident} добавлена.')
            case ['lab', 'list']:
                show(list(c.labs.values()))
            case ['lab', 'show', ident]:
                show(c.get_lab(ident))
            case ['lab', 'search', query]:
                show(c.search_labs(query))
            case ['submit', student, lab, score, *comment] if len(comment) <= 1:
                s = self.change(lambda: c.submit(student, lab, float(score), ' '.join(comment)))
                print(f'Сохранена попытка № {s.attempt}.')
            case ['submission', ('accept' | 'reject') as action, student, lab, attempt, *comment] if len(comment) <= 1:
                status = 'accepted' if action == 'accept' else 'rejected'
                self.change(lambda: c.set_status(student, lab, int(attempt), status, comment[0] if comment else None))
                print('Попытка принята.' if action == 'accept' else 'Попытка отклонена.')
            case ['history', student]:
                c.get_student(student)
                show(list(c.history(student)))
            case ['report', 'student', student]:
                show(c.student_report(student))
            case ['report', 'group']:
                show(c.group_report())
            case ['report', 'lab', lab]:
                show(c.lab_report(lab))
            case ['report', 'missing']:
                show(c.missing_report())
            case ['top', limit]:
                show(c.top(int(limit)))
            case ['import', kind, path]:
                accepted, errors = self.change(lambda: storage.import_csv(c, path, kind))
                print(f'Принято: {accepted}, отклонено: {len(errors)}')
                show(errors) if errors else None
            case ['export', 'json', path]:
                storage.export_json(c, path)
                print('JSON экспортирован.')
            case ['export', 'csv', path]:
                storage.export_csv(c, path)
                print('CSV экспортирован.')
            case ['snapshot', 'create']:
                self.manual_snapshot = c.snapshot()
                print('Снимок создан.')
            case ['snapshot', 'restore']:
                if self.manual_snapshot is None:
                    raise ValidationError('Нет снимка')
                self.change(lambda: c.restore(self.manual_snapshot))
                print('Снимок восстановлен.')
            case ['undo']:
                if not self.undo_stack:
                    raise ValidationError('Нет изменений для отмены')
                c.restore(self.undo_stack.pop())
                print('Последнее изменение отменено.')
            case ['memory']:
                show(memory(c))
            case ['memory', 'profile']:
                show(profile(c))
            case _:
                raise ValidationError('Неизвестная команда или неверные аргументы. Введите help.')
        return False


def main():
    logging.basicConfig(filename='course_tracker.log', level=logging.INFO, encoding='utf-8', format='%(asctime)s %(levelname)s %(message)s')
    tracemalloc.start()
    path = Path('data/state.json')
    try:
        cli = CLI(storage.load(path), path)
    except CourseError as error:
        print(error)
        return 1
    print('CourseTracker 1.0\nВведите help для просмотра команд.')
    while True:
        try:
            line = input('course-tracker> ')
            if cli.execute(line):
                print('Работа завершена.')
                return 0
        except (EOFError, KeyboardInterrupt):
            print()
            try:
                cli.execute('save')
            except CourseError as error:
                print(error)
                return 1
            return 0
        except (CourseError, ValueError, TypeError) as error:
            print(f'Ошибка: {error}')
