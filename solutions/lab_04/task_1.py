from collections.abc import Iterable
from task_2 import StepRange

def consume(iterable: Iterable) -> list:
    """Возвращает список с элементами заданного итерированного объекта."""
    result = list()
    iterator = iter(iterable)
    while True:
        try:
            result.append(next(iterator))
        except StopIteration:
            break
    return result

def my_enumerate(iterable: Iterable, start=0) -> list[tuple]:
    """Возвращает список кортежей с индексами и значениями заданного итерируемого объекта."""
    result = list()
    obj = iter(iterable)
    while True:
        try:
            result.append((start, next(obj)))
            start += 1
        except StopIteration:
            break
    return result

def my_zip(first: Iterable, second: Iterable) -> list[tuple]:
    """Возвращает список кортежей с парами значений двух заданных итерируемых объектов."""
    result = list()
    first_iter = iter(first)
    second_iter = iter(second)
    while True:
        try:
            element1 = next(first_iter)
            element2 = next(second_iter)
            result.append((element1, element2))
        except StopIteration:
            break
    return result

if __name__ == "__main__":
    print('Выберите запуск:' \
    '\n1. Исследование итератора ' \
    '\n2. Функция consume ' \
    '\n3. Практичсекое расширение')
    cmd = input()
    match cmd:
        case '1':
            print('---Исследование итератора---')
            print()

            values = [10, 20, 30]
            iterator = iter(values)

            print(f'Список values: {values}')
            print(f'Итератор values - iterator: {iterator}')
            print()

            print(f'iterator is values: {iterator is values}')
            print(f'iter(iterator) is iterator: {iter(iterator) is iterator}')
            print()
            
            print(f'Первый вызов next(iterator): {next(iterator)}')
            print(f'Второй вызов next(iterator): {next(iterator)}')
            print(f'Третий вызов next(iterator): {next(iterator)}')
            print('Четвертый вызов next(iterator) закомментирован, т. к. ' \
            '\nвыводит исключение StopIteration.')
            #print(next(iterator))

        case '2':
            print('    ---Запуск функции consume---\n')

            obj_list = [10, 20, 30]
            obj_tuple = (10, 20, 30)
            obj_str = '10 20 30'
            obj_range = range(10)
            obj_iter = iter(obj_list)
            next(obj_iter)

            print('    --first call--')

            print(f'tuple:   {consume(obj_tuple)}')
            print(f'string:  {consume(obj_str)}')
            print(f'range:   {consume(obj_range)}')
            print('         ---     ')
            print(f'list:    {consume(obj_list)}')            
            print(f'iterator:   {consume(obj_iter)}')
            print()

            print('    --second call--')

            print('list:', consume(obj_list))
            print('iterator:', consume(obj_iter))

        case '3':
            print('    ---Практическое расширение---')

            obj_list = [10, 20, 30]
            obj_str = '10 20 30'
            obj_range = range(10)
            obj_steprange = StepRange(2, 11, 3)

            print('\n   --Запуск функции my_enumerate()--')
            print(f'list: {my_enumerate(obj_list)}')
            print(f'string: {my_enumerate(obj_str)}')
            print(f'range: {my_enumerate(obj_range)}')
            print(f'StepRange из задания 2: {my_enumerate(obj_steprange)}')

            print('\n   --Запуск функции my_zip()--')
            print(f'list x list: {my_zip(obj_list, obj_list)}')
            print(f'list x string: {my_zip(obj_list, obj_str)}')
            print(f'string x range: {my_zip(obj_str,obj_range)}')            
            print(f'range x list: {my_zip(obj_range, obj_list)}')
            print(f'StepRange x list: {my_zip(obj_steprange, obj_list)}')

        case _:
                pass

