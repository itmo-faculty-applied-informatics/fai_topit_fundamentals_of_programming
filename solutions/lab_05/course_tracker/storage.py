import csv
import json
import os
import tempfile
from dataclasses import asdict
from datetime import date, datetime
from pathlib import Path
from .models import Student, Laboratory, Submission
from .services import Course
from .exceptions import CourseError, StorageError, ValidationError


def to_dict(course):
    students = [asdict(s) for s in course.students.values()]
    labs = [asdict(l) for l in course.labs.values()]
    submissions = [asdict(s) for s in course.submissions]
    for s in students:
        s['registered_at'] = s['registered_at'].isoformat()
    for l in labs:
        l['deadline'] = l['deadline'].isoformat()
        l['tags'] = sorted(l['tags'])
    for s in submissions:
        s['submitted_at'] = s['submitted_at'].isoformat()
    return {'students': students, 'labs': labs, 'submissions': submissions}


def from_dict(data):
    course = Course()
    for row in data['students']:
        course.add_student(Student(**{**row, 'registered_at': date.fromisoformat(row['registered_at'])}))
    for row in data['labs']:
        course.add_lab(Laboratory(**{**row, 'deadline': date.fromisoformat(row['deadline']), 'tags': set(row['tags'])}))
    for row in data['submissions']:
        course.add_attempt(Submission(**{**row, 'submitted_at': datetime.fromisoformat(row['submitted_at'])}))
    return course


def atomic_write(path, writer):
    path = Path(path)
    temp = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', newline='', dir=path.parent, delete=False) as file:
            temp = Path(file.name)
            writer(file)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp, path)
    except (OSError, ValueError, TypeError) as error:
        raise StorageError(str(error)) from error
    finally:
        if temp is not None and temp.exists():
            temp.unlink()


def save(course, path):
    atomic_write(path, lambda f: json.dump(to_dict(course), f, ensure_ascii=False, indent=2))


def load(path):
    path = Path(path)
    if not path.exists():
        return Course()
    try:
        return from_dict(json.loads(path.read_text(encoding='utf-8')))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, CourseError) as error:
        raise StorageError(f'Ошибка загрузки {path}: {error}') from error


def import_csv(course, path, kind):
    required = {'students': {'student_id', 'full_name', 'group'}, 'submissions': {'student_id', 'laboratory_id', 'score'}}
    if kind not in required:
        raise ValidationError('Импорт: students или submissions')
    accepted, errors = 0, []
    try:
        with open(path, encoding='utf-8-sig', newline='') as file:
            reader = csv.DictReader(file)
            if not required[kind].issubset(reader.fieldnames or []):
                raise ValidationError('Некорректные заголовки CSV')
            for row in reader:
                try:
                    if None in row or any(row[k] is None for k in required[kind]):
                        raise ValidationError('Некорректное число столбцов')
                    if kind == 'students':
                        course.add_student(Student(row['student_id'], row['full_name'], row['group']))
                    else:
                        course.submit(row['student_id'], row['laboratory_id'], float(row['score']), row.get('comment') or '')
                    accepted += 1
                except (CourseError, ValueError, TypeError, KeyError) as error:
                    errors.append(f'Строка {reader.line_num}: {error}')
    except (OSError, csv.Error, UnicodeError) as error:
        raise StorageError(str(error)) from error
    return accepted, errors


def export_json(course, path):
    atomic_write(path, lambda f: json.dump({'students': list(course.reports()), 'groups': course.group_report(),
                                           'labs': [course.lab_report(lab) for lab in course.labs]}, f, ensure_ascii=False, indent=2))


def export_csv(course, path):
    def write(file):
        fields = ['id', 'name', 'group', 'attempts', 'best', 'best_max', 'average', 'completed', 'total_labs', 'missing', 'rating']
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for row in course.reports():
            writer.writerow({**row, 'missing': ','.join(row['missing'])})
    atomic_write(path, write)
