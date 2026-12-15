import logging
import sys
import tracemalloc
from functools import wraps


def logged(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        try:
            result = function(*args, **kwargs)
        except Exception:
            logging.exception('Ошибка команды')
            raise
        logging.info('Команда выполнена')
        return result
    return wrapper


def memory(course):
    current, peak = tracemalloc.get_traced_memory()
    return {'students': len(course.students), 'labs': len(course.labs), 'submissions': len(course.submissions),
            'outer_bytes': {name: sys.getsizeof(getattr(course, name)) for name in ('students', 'labs', 'submissions')},
            'current_bytes': current, 'peak_bytes': peak}


def profile(course):
    # Equivalent calculation on actual reports, then a repeated stream for small courses.
    def records():
        for _ in range(1000):
            yield from course.reports()
    def run(lazy):
        tracemalloc.reset_peak()
        baseline, _ = tracemalloc.get_traced_memory()
        source = records() if lazy else list(records())
        total = sum(r['rating'] for r in source)
        _, peak = tracemalloc.get_traced_memory()
        return {'sum': total, 'extra_peak_bytes': max(0, peak-baseline)}
    return {'generator': run(True), 'list': run(False), 'repetitions': 1000}
