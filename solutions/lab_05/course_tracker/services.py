from collections import Counter
from contextlib import contextmanager
from copy import deepcopy
from .models import Student, Laboratory, Submission
from .exceptions import ValidationError, DuplicateError, NotFoundError


class Course:
    def __init__(self):
        self.students = {}
        self.labs = {}
        self.submissions = []

    def __len__(self):
        return len(self.students)

    def __iter__(self):
        return iter(self.students.values())

    def __contains__(self, student_id):
        return student_id in self.students

    def add_student(self, student: Student):
        if student.student_id in self.students:
            raise DuplicateError('Студент уже существует')
        self.students[student.student_id] = student
        return student

    def add_lab(self, lab: Laboratory):
        if lab.laboratory_id in self.labs:
            raise DuplicateError('Работа уже существует')
        self.labs[lab.laboratory_id] = lab
        return lab

    def get_student(self, student_id):
        if student_id not in self.students:
            raise NotFoundError(f'Студент {student_id} не найден')
        return self.students[student_id]

    def get_lab(self, lab_id):
        if lab_id not in self.labs:
            raise NotFoundError(f'Работа {lab_id} не найдена')
        return self.labs[lab_id]

    def set_active(self, student_id, active):
        self.get_student(student_id).active = active

    def list_students(self, order='name'):
        keys = {'name': lambda s: (s.full_name.casefold(), s.student_id),
                'group': lambda s: (s.group.casefold(), s.full_name.casefold(), s.student_id),
                'id': lambda s: s.student_id}
        if order not in keys:
            raise ValidationError('Сортировка: name, group, id')
        return sorted(self.students.values(), key=keys[order])

    def search_students(self, query):
        q = query.casefold()
        return [s for s in self.list_students() if any(q in v.casefold() for v in (s.student_id, s.full_name, s.group))]

    def search_labs(self, query):
        q = query.casefold()
        return [lab for lab in self.labs.values() if any(q in v.casefold() for v in (lab.title, lab.description, *lab.tags))]

    def history(self, student_id=None, lab_id=None):
        for s in self.submissions:
            if (student_id is None or s.student_id == student_id) and (lab_id is None or s.laboratory_id == lab_id):
                yield s

    def add_attempt(self, submission):
        self.get_student(submission.student_id)
        lab = self.get_lab(submission.laboratory_id)
        if submission.score > lab.max_score:
            raise ValidationError(f'Балл выше максимума {lab.max_score}')
        expected = 1 + max((s.attempt for s in self.history(submission.student_id, submission.laboratory_id)), default=0)
        if submission.attempt != expected:
            raise ValidationError(f'Ожидается попытка {expected}')
        self.submissions.append(submission)
        return submission

    def submit(self, student_id, lab_id, score, comment=''):
        if not self.get_student(student_id).active:
            raise ValidationError('Студент деактивирован')
        attempt = 1 + max((s.attempt for s in self.history(student_id, lab_id)), default=0)
        return self.add_attempt(Submission(student_id, lab_id, attempt, score, comment=comment))

    def set_status(self, student_id, lab_id, attempt, status, comment=None):
        if status not in {'accepted', 'rejected'}:
            raise ValidationError('Некорректный статус')
        for s in self.history(student_id, lab_id):
            if s.attempt == attempt:
                s.status = status
                if comment is not None:
                    s.comment = comment
                return s
        raise NotFoundError('Попытка не найдена')

    def best_score(self, student_id, lab_id):
        self.get_student(student_id)
        self.get_lab(lab_id)
        return max((s.score for s in self.history(student_id, lab_id)), default=None)

    def average_score(self, student_id):
        self.get_student(student_id)
        scores = [s.score for s in self.history(student_id)]
        return sum(scores) / len(scores) if scores else 0.0

    def missing(self, student_id):
        self.get_student(student_id)
        completed = {s.laboratory_id for s in self.history(student_id) if s.status == 'accepted'}
        return [lab for lab in self.labs if lab not in completed]

    def student_report(self, student_id):
        student = self.get_student(student_id)
        attempts = list(self.history(student_id))
        missing = self.missing(student_id)
        best = max(attempts, key=lambda s: s.score / self.labs[s.laboratory_id].max_score, default=None)
        accepted = {}
        for s in attempts:
            if s.status == 'accepted':
                accepted[s.laboratory_id] = max(accepted.get(s.laboratory_id, 0), s.score / self.labs[s.laboratory_id].max_score)
        rating = 100 * sum(accepted.values()) / len(self.labs) if self.labs else 0.0
        return {'id': student_id, 'name': student.full_name, 'group': student.group,
                'attempts': len(attempts), 'best': None if best is None else best.score,
                'best_max': None if best is None else self.labs[best.laboratory_id].max_score,
                'average': self.average_score(student_id), 'completed': len(self.labs)-len(missing),
                'total_labs': len(self.labs), 'missing': missing, 'rating': round(rating, 8)}

    def reports(self):
        for student in self: 
            yield self.student_report(student.student_id)

    def top(self, limit=5):
        if limit <= 0:
            raise ValidationError('Лимит должен быть положительным')
        rows = sorted(self.reports(), key=lambda r: (-r['rating'], r['id']))
        if len(rows) <= limit:
            return rows
        threshold = rows[limit-1]['rating']
        return [r for r in rows if r['rating'] >= threshold]

    def lab_report(self, lab_id):
        lab = self.get_lab(lab_id)
        attempts = list(self.history(lab_id=lab_id))
        bins = {'0–24%': 0, '25–49%': 0, '50–74%': 0, '75–100%': 0}
        for s in attempts:
            key = list(bins)[min(3, int(4*(s.score/lab.max_score)))]
            bins[key] += 1
        return {'lab': lab.title, 'attempts': len(attempts), 'best': max((s.score for s in attempts), default=None),
                'average': sum(s.score for s in attempts)/len(attempts) if attempts else 0,
                'accepted_students': len({s.student_id for s in attempts if s.status == 'accepted'}),
                'distribution': bins}

    def group_report(self):
        groups = {}
        for r in self.reports():
            groups.setdefault(r['group'], []).append(r)
        return [{'group': group, 'students': len(rows), 'attempts': sum(r['attempts'] for r in rows),
                 'average_rating': sum(r['rating'] for r in rows)/len(rows),
                 'completed': sum(r['completed'] for r in rows)} for group, rows in sorted(groups.items())]

    def missing_report(self):
        return [{'id': s.student_id, 'missing': self.missing(s.student_id)} for s in self]

    def snapshot(self):
        return deepcopy(self)

    def restore(self, snapshot):
        copy = snapshot.snapshot()
        self.students, self.labs, self.submissions = copy.students, copy.labs, copy.submissions

    @contextmanager
    def transaction(self):
        before = self.snapshot()
        try:
            yield
        except Exception:
            self.restore(before)
            raise
