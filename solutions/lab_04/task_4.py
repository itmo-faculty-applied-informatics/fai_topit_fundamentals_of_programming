from dataclasses import dataclass


@dataclass
class Submission:
    """
    Работа студента.
    """
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self) -> None:
        """Проверяет корректность данных после создания объекта."""
        if not self.student_id.strip():
            raise ValueError("Идентификатор студента не может быть пустым")

        if not self.laboratory_id.strip():
            raise ValueError("Идентификатор лабораторной работы не может быть пустым")

        if self.attempt <= 0:
            raise ValueError("Номер попытки должен быть положительным.")

        if not 0 <= self.score <= 100:
            raise ValueError("Результат должен находиться в диапазоне от 0 до 100.")

    def score_gt(self, other: object) -> bool:
        """Сравнивает работы по результату."""
        if not isinstance(other, Submission):
            return None
        return self.score > other.score

    def attempt_lt(self, other: object) -> bool:
        """Сравнивает работы по номеру попытки."""
        if not isinstance(other, Submission):
            return None
        return self.attempt < other.attempt


class Student:
    """Студент и список его сданных лабораторных работ."""

    def __init__(self, student_id: str, name: str):
        """Создает студента с пустым списком работ."""
        if not self.is_valid_id(student_id):
            raise ValueError("Некорректный идентификатор студента.")

        if not name.strip():
            raise ValueError("Имя студента не может быть пустым.")

        self.student_id = student_id
        self.name = name
        self.__submissions = list()

    @staticmethod
    def is_valid_id(student_id: str) -> bool:
        """Проверяет, что идентификатор является непустой строкой."""
        return isinstance(student_id, str) and bool(student_id.strip())

    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> "Student":
        """Создает студента по полному имени."""
        return cls(student_id, full_name.strip())

    def add_submission(self, submission: Submission) -> None:
        """Добавляет работу, принадлежащую этому студенту."""
        if not isinstance(submission, Submission):
            raise TypeError("Можно добавлять только объекты Submission.")

        if submission.student_id != self.student_id:
            raise ValueError("Работа принадлежит другому студенту.")

        self.__submissions.append(submission)

    @property
    def get_submissions(self) -> list:
        """Возвращает список работ студента."""
        return self.__submissions

    @property
    def average_score(self) -> float:
        """Возвращает средний результат всех работ студента."""
        results = [work.score for work in self.__submissions]
        if not results: return 0.0
        
        return sum(results) / len(results)

    def best_score(self, laboratory_id: str) -> float:
        """Возвращает результат лучшей попытки студента."""
        this_laboratory = [work.score for work in self.__submissions if work.laboratory_id == laboratory_id]
        if not this_laboratory: return 0.0
        
        return max(this_laboratory)

    def sorted_submissions_results(self) -> list:
        """Возвращает новый список работ, отсортированный по результатам."""
        return sorted(self.__submissions,key=lambda x:x.score)

    def sorted_submissions_attempts(self) -> list:
        """Возвращает новый список работ, отсортированный по результатам."""
        return sorted(self.__submissions,key=lambda x:x.attempt)

    def __len__(self) -> int:
        """Возвращает количество попыток сдачи."""
        return len(self.__submissions)

    def __iter__(self):
        """Возвращает итератор по работам студента."""
        return iter(self.__submissions)

    def __str__(self) -> str:
        """Возвращает краткое человекочитаемое описание студента."""
        return f"Студент {self.name} (id={self.student_id}), средний балл: {self.average_score}"

    def __repr__(self) -> str:
        """Возвращает однозначное представление объекта для отладки."""
        return (
            f"Student(student_id={self.student_id!r}, "
            f"name={self.name!r}, submissions={len(self.__submissions)})"
        )


class Course:
    """Учебный курс, содержащий студентов."""

    def __init__(self):
        """Создает пустой курс."""
        self.__students = dict()

    def add_student(self, student: Student) -> None:
        """Добавляет студента в курс."""
        if not isinstance(student, Student):
            raise TypeError("Можно добавлять только объекты Student.")

        if student.student_id in self.__students:
            raise ValueError("Студент с таким идентификатором уже есть.")

        self.__students[student.student_id] = student

    def get_student(self, student_id: str) -> Student:
        """Находит студента по идентификатору."""
        if student_id not in self.__students:
            raise KeyError(f"Студент с идентификатором {student_id} не найден.")

        return self.__students[student_id]

    def submit(self, submission: Submission) -> None:
        """Передает работу студенту."""
        student = self.get_student(submission.student_id)
        student.add_submission(submission)

    def top_students(self, limit: int = 3) -> list:
        """Возвращает студентов с наибольшим средним результатом."""
        if limit < 0:
            raise ValueError("Лимит не может быть отрицательным.")

        students = list(self.__students.values())
        students.sort(key=lambda student: student.average_score, reverse=True)
        return students[:limit]

    def __contains__(self, student_id: str) -> bool:
        """Проверяет наличие записи о студенте."""
        return student_id in self.__students

    def __len__(self) -> int:
        """Возвращает количество студентов в курсе."""
        return len(self.__students)

    def __iter__(self):
        """Позволяет перебирать студентов курса."""
        return iter(self.__students.values())


if __name__ == "__main__":
    print("---Модель предметной области---")

    course = Course()
    student1 = Student.from_full_name("1", "Иванов Иван")
    student2 = Student("2", "Петрова Анна")
    student3 = Student("3", "Сидоров Максим")

    course.add_student(student1)
    course.add_student(student2)
    course.add_student(student3)

    course.submit(Submission("1", "LAB1", 1, 72.0))
    course.submit(Submission("1", "LAB1", 2, 91.0, "Исправлены ошибки"))
    course.submit(Submission("1", "LAB2", 1, 85.0))
    course.submit(Submission("2", "LAB1", 1, 96.0))
    course.submit(Submission("2", "LAB2", 1, 88.0))
    course.submit(Submission("3", "LAB1", 1, 67.0))

    print("\n--Студенты курса--")
    for student in course:
        print(f"{student.name}  Средний результат: {student.average_score}")

    print("\n--Стандартные операции--")
    print(f"len(course): {len(course)}")
    print(f"'1' in course: {'1' in course}")
    print(f"len(student1): {len(student1)}")
    print(f"next(iter(student1)): {next(iter(student1))}")

    print("\n--Работы студента 1--")
    print(f"Список работ: {student1.get_submissions}")
    print(f"Лучшая оценка за LAB1: {student1.best_score('LAB1')}")
    print(f"Отсортированные работы: {student1.sorted_submissions_results()}")

    print("\n--Лучшие студенты курса--")
    for student in course.top_students():
        print(f"{student.name}: {student.average_score}")

    print("\n--Представления объектов--")
    print(f'str: {str(student1)}')
    print(f'repr: {repr(student1)}')


    print('-----------------------------------------------------------')
