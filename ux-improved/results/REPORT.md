# Отчёт по лабораторной № 4

**Автор:** Иванов Иван Иванович
**Группа:** 1.1
**Сформировано:** 2026-10-29T23:31:39+03:00
**Python:** 3.14.3
**SHA-256 решений:** 2f73b72b804e050c6bedf2cca5e7c86880d7e67d68caef1bddd034fbd1a75c43

Отчёт сформирован программой из текущих файлов. Ошибки заготовок показаны как ошибки, а не как выполненные задания.

## Проверка кода

| Группа | Пройдено | Баллы |
| --- | --- | --- |
| q1 | 4/4 | 0.50/0.5 |
| q2 | 5/5 | 1.00/1 |
| q3 | 6/6 | 1.50/1.5 |
| q4 | 6/6 | 2.00/2 |
| q5 | 5/5 | 1.50/1.5 |
| q6 | 8/8 | 1.00/1 |
| q7 | 4/4 | 1.00/1 |
| q8 | 4/4 | 1.00/1 |
| q9 | 4/4 | 1.50/1.5 |

Разминка: 4/16 первых ответов; 0.25/1.
Итого: **11.25/12**, предварительная оценка **5/5**.

Разминка ещё не завершена; неотвеченные вопросы пока дают 0 баллов.

## Состояния итераторов

```json
{
  "calls": [
    {
      "call": "next(a)",
      "result": 0
    },
    {
      "call": "next(a)",
      "result": 1
    },
    {
      "call": "next(b)",
      "result": 0
    }
  ],
  "new_pass": [
    0,
    1,
    2
  ],
  "a_remaining": [
    2
  ],
  "b_remaining": [
    1,
    2
  ]
}
```

## Ленивый конвейер и пакеты

```json
{
  "first_two": [
    11.333333333333334,
    12.333333333333334
  ],
  "remaining": [
    11.333333333333334
  ],
  "exhausted": [],
  "new_pipeline": [
    11.333333333333334,
    12.333333333333334,
    11.333333333333334
  ],
  "batches": [
    [
      12.333333333333334,
      11.333333333333334
    ]
  ]
}
```

## Модель сдачи работ

```json
{
  "name": "Анна Иванова",
  "attempts": 2,
  "average": 80.0,
  "best": 100,
  "snapshot_length": 1,
  "equal_by_fields": true,
  "sorted_scores": [
    60,
    100
  ],
  "str": "Анна Иванова (s1)",
  "repr": "Student('s1', 'Анна Иванова')"
}
```

## Поиск найденного числа

```json
{
  "found": true,
  "visited": 33334,
  "arithmetic_found": true
}
```

## Поиск отсутствующего числа

```json
{
  "found": false,
  "visited": 33334,
  "arithmetic_found": false
}
```

## Память: 100 000 значений

```json
{
  "lazy_sum": 4949554.5,
  "eager_sum": 4949554.5,
  "lazy_peak": 2486,
  "eager_peak": 7201696
}
```

## Журнал, новый вид события и представления

```json
{
  "summary": {
    "student_events": [
      {
        "type": "AttendanceEvent",
        "description": "s1: посещение Python",
        "created_at": "2026-10-29T10:00:00"
      },
      {
        "type": "CommentEvent",
        "description": "s1: комментарий Практика выполнена",
        "created_at": "2026-10-29T10:00:00"
      },
      {
        "type": "SubmissionEvent",
        "description": "s1: lab4, попытка 1, балл 60",
        "created_at": "2026-10-29T10:00:00"
      },
      {
        "type": "SubmissionEvent",
        "description": "s1: lab4, попытка 2, балл 90",
        "created_at": "2026-10-30T10:00:00"
      }
    ],
    "submissions": [
      {
        "type": "SubmissionEvent",
        "description": "s1: lab4, попытка 1, балл 60",
        "created_at": "2026-10-29T10:00:00"
      },
      {
        "type": "SubmissionEvent",
        "description": "s2: lab4, попытка 1, балл 70",
        "created_at": "2026-10-29T11:00:00"
      },
      {
        "type": "SubmissionEvent",
        "description": "s3: lab4, попытка 1, балл 80",
        "created_at": "2026-10-29T12:00:00"
      },
      {
        "type": "SubmissionEvent",
        "description": "s1: lab4, попытка 2, балл 90",
        "created_at": "2026-10-30T10:00:00"
      }
    ],
    "first_three": [
      {
        "type": "AttendanceEvent",
        "description": "s1: посещение Python",
        "created_at": "2026-10-29T10:00:00"
      },
      {
        "type": "CommentEvent",
        "description": "s1: комментарий Практика выполнена",
        "created_at": "2026-10-29T10:00:00"
      },
      {
        "type": "SubmissionEvent",
        "description": "s1: lab4, попытка 1, балл 60",
        "created_at": "2026-10-29T10:00:00"
      }
    ],
    "timeline": "2026-10-29T10:00:00 | s1: посещение Python\n2026-10-29T10:00:00 | s1: комментарий Практика выполнена\n2026-10-29T10:00:00 | s1: lab4, попытка 1, балл 60\n2026-10-29T11:00:00 | s2: посещение Python\n2026-10-29T11:00:00 | s2: комментарий Практика выполнена\n2026-10-29T11:00:00 | s2: lab4, попытка 1, балл 70\n2026-10-29T12:00:00 | s3: посещение Python\n2026-10-29T12:00:00 | s3: комментарий Практика выполнена\n2026-10-29T12:00:00 | s3: lab4, попытка 1, балл 80\n2026-10-30T10:00:00 | s1: lab4, попытка 2, балл 90",
    "score_count": 4,
    "score_sum": 300,
    "score_average": 75.0
  },
  "deadline_timeline": "2026-10-29T10:00:00 | s1: срок lab4 до 2026-11-01T12:00:00",
  "named_predicate_before": 4,
  "named_predicate_after": 5,
  "lambda_count": 5
}
```

## Схема интерфейсов задания

```mermaid
classDiagram
    Course o-- Student : students
    Student o-- Submission : submissions
    CourseEvent <|-- SubmissionEvent
    CourseEvent <|-- AttendanceEvent
    CourseEvent <|-- CommentEvent
    CourseEvent <|-- DeadlineEvent
    CourseJournal o-- CourseEvent : events
    ScoreView --> CourseJournal
    FilteredJournalView --> CourseJournal
```

Это схема связей из условий; она не доказывает корректность реализации.

## Два коротких вывода студента

Что вы поняли при выполнении работы?

<!-- student:reflection:start -->
[Заполните 1–3 предложения]
<!-- student:reflection:end -->

Какую ошибку вы исправили? Укажите вход и причину.

<!-- student:fixed_case:start -->
[Заполните 1–3 предложения]
<!-- student:fixed_case:end -->

## Хеши файлов решений

| Файл | SHA-256 |
| --- | --- |
| tasks/demo.py | 955558d9c395763fcb732fa415f36361165ed521f0678e6197fae3f490363c3e |
| tasks/experiments.py | a1bb41ef3be7ea317144b3e55b5dd9a2ee3ab05bacfb0628887c7fae9a3f8132 |
| tasks/extensions.py | ea12f43ee14978ea19ccc1e1c4ebd3dc5d27730c987e04d508e6eb07d2be13d8 |
| tasks/journal_extensions.py | 8592d26e5f400f49184f61c3d8a42209b0104b4993c1bc8261b16e56c842a783 |
| tasks/task_1.py | 308a802645e7baaf8a0d9ae2052d90d2d7dacd3704e63949b38e8b43abd57161 |
| tasks/task_2.py | c64fd5b24deec04e6a18b6d525f82b2d7d2b3321a61509a0110fb1c15681a4b6 |
| tasks/task_3.py | ae01c2f7e0b65c29e9d18d45ecd9841ecc38b89b4c980991db07cd9614a726ac |
| tasks/task_4.py | bc42286d5bc67b26dca9fa8fe673412c27ba7ba8d738f6b2fb9dec82479e206b |
| tasks/task_5.py | 568c57ae83ee2376f7681f8c770399f146ab8a3d0ca352d26aa282ffddb1289c |

Проверка после клонирования: python lab.py --verify.
Хеши фиксируют байты файлов. Преподаватель повторно запускает тесты.
После изменения отчёта или решений снова выполните python lab.py --report.
