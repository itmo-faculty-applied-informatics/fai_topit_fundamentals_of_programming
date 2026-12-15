# CourseTracker 1.0
Консольное приложение для учета студентов, лабораторных работ и попыток. Python 3.11+. Для работы используются только стандартные модули; pytest нужен для тестов.

## Установка и запуск
Из директории `lab_05`:
```bash
python -m venv .venv
```
Windows PowerShell: ` .\.venv\Scripts\Activate.ps1` (или запускайте `.venv\Scripts\python.exe` напрямую). Linux/macOS: `source .venv/bin/activate`.
```bash
python -m pip install -r requirements.txt
python -m pytest -q
python -m course_tracker
```
Состояние автоматически загружается из `data/state.json`, записывается при save/exit; журнал — `course_tracker.log`.

## Команды
```text
help | exit | save
student add ID "Имя Фамилия" GROUP
student list [name|group|id]
student show ID
student search QUERY
student activate ID
student deactivate ID
lab add ID "Название" MAX YYYY-MM-DD TAG1,TAG2 ["Описание"]
lab list
lab show ID
lab search QUERY
submit STUDENT LAB SCORE ["Комментарий"]
submission accept STUDENT LAB ATTEMPT
submission reject STUDENT LAB ATTEMPT ["Комментарий"]
history STUDENT
report student ID
report group
report lab ID
report missing
top N
import students PATH
import submissions PATH
export json PATH
export csv PATH
snapshot create
snapshot restore
undo
memory
memory profile
```
Пример: `student add s001 "Анна Смирнова" P3120`, `lab add lab_01 "Базовые типы" 100 2026-10-15 python,types`, `submit s001 lab_01 87.5 "Первая попытка"`, `submission accept s001 lab_01 1`, `report student s001`.

## Форматы данных
CSV студентов: `student_id,full_name,group`. CSV попыток: `student_id,laboratory_id,score,comment` (comment необязателен). Импорт создает новые попытки со статусом submitted, автоматически назначает номер и время. Некорректные строки пропускаются с объяснением; примеры в data/ намеренно содержат ошибочные строки. Для импорта попыток нужна работа lab_01.

JSON состояния содержит массивы students, labs, submissions; даты и время ISO 8601, теги — массив строк, статус — submitted/accepted/rejected. JSON экспорта содержит отчеты students, groups, labs; CSV экспорта — один отчет на студента с полями id,name,group,attempts,best,best_max,average,completed,total_labs,missing,rating.

## Архитектура
- models.py — dataclass-модели и локальная валидация;
- services.py — курс, операции, генераторы, статистика и транзакции;
- storage.py — JSON, CSV, атомарная запись;
- cli.py — shlex, match/case, ввод/вывод и undo;
- diagnostics.py — логирование и измерения памяти;
- exceptions.py — исключения предметной области;
- tests/ — модульные тесты pytest.

## Принятые решения и ограничения
Работа считается выполненной только при accepted. Лучший балл в индивидуальном отчете выбирается по доле от максимума соответствующей работы, средний — арифметическое среднее сырых баллов всех попыток. Рейтинг — среднее лучших принятых нормированных результатов по всем работам, несданная работа равна нулю; при равенстве на границе top включаются все равные. Деактивированные студенты сохраняются в отчетах, новые сдачи для них запрещены. Дедлайн хранится, но не запрещает сдачу после него. Приложение однопользовательское, без параллельных изменений. Снимки и undo живут в памяти текущего процесса, состояние сохраняется в JSON. Полное копирование курса и линейный поиск попыток подходят для учебного объема, но не для больших БД. `sys.getsizeof` измеряет только внешние контейнеры; tracemalloc показывает отслеживаемые Python-аллокации, а не весь RSS процесса.

## Демонстрация
`demo_commands.txt` содержит полный сценарий с преднамеренными ошибками. Запуск в чистой копии проекта: Linux `python -m course_tracker < demo_commands.txt`; PowerShell `Get-Content -Encoding UTF8 demo_commands.txt | python -m course_tracker` (при необходимости настройте UTF-8 консоли). Результаты контрольного запуска в demo_output.txt и reload_output.txt. Повторный запуск сценария в уже заполненной базе даст ошибки дублирования — используйте отдельную чистую копию.
