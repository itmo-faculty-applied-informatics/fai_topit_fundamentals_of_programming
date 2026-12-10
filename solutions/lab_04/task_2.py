class StepRange:     
    """
    Класс `StepRange` представляет последовательность целых чисел с произвольным 
    ненулевым шагом.
    
    args:
    start: int - начало диапазона
    stop: int - конец диапазона
    step: int - шаг

    methods:
    __init__: инициализация класса
    __iter__: возвращает итератор экзмпляра `StepRange`(объект `StepRangeIterator`)
    __list__: возвращает список всех элементов последовательности
    __len__: возвращает длину последовательности
    __contains__: проверает наличие элемента в последовательности
    __repr__: возвращает строковое представление объекта
    """
    def __init__(self,
                 start: int,
                 stop: int,
                 step: int):
        """Инициализация объекта класса StepRange."""
        if step == 0:
            raise ValueError("Step cannot be zero")

        if step > 0 and start > stop:
            raise ValueError(f"Step is positive: Start cannot be greater than stop")

        if step < 0 and start < stop:
            raise ValueError("Step is negative: Start cannot be less than stop")
        
        self.start = start
        self.stop = stop
        self.step = step

    def __iter__(self):
        """Создание итератора для объектов класса StepRange. Итератор - StepRangeIterator."""
        iterator = StepRangeIterator(self)
        return iterator

    def __list__(self) -> list:
        """Создание списка с элементами последовательности."""
        out = list()
        iterator = StepRangeIterator(self)
        
        if self.step > 0:
            while True:
                try:
                    out.append(next(iterator))
                except StopIteration:
                    return out

    def __len__(self) -> int:
        """Возвращает количество элементов последовательности."""
        try: next(iter(self))
        except StopIteration: return 0
        return abs(self.stop - self.start - 1)//abs(self.step) + 1

    def __contains__(self,
                     element: int) -> bool:
        """Проверяет включение элемента в последовательность."""
        if self.step > 0 and self.start <= element < self.stop: return (element - self.start)%self.step == 0
        elif self.step < 0 and self.start >= element > self.stop: return (element - self.start)%self.step == 0
        else: return False

    def __repr__(self) -> str:
        """Выводит строковое представление объекта."""
        return f'StepRange({self.start}, {self.stop}, {self.step})'


class StepRangeIterator:
    """
    Класс StepRangeIterator - итератор экземпляров 
    объектов класса StepRange. С помощью одного итератора возможен только один обход по объекту.
    
    args:
    step_range: StepRange - объект StepRange

    methods:
    __init__: инициализация класса
    __iter__: возвращает итератор
    __next__: возвращает текущее значение, итератор делает шаг вперед
    """
    def __init__(self,step_range: StepRange):
        """Инициализация объекта класса StepRangeIterator."""
        self.step_range = step_range
        self.current = step_range.start

    def __iter__(self):
        """Создание итератора от итератора - возвращает сам себя."""
        return self

    def __next__(self) -> int:
        """Возвращает следующий элемент. Итератор делает шаг."""
        if self.step_range.step > 0:
            if self.current < self.step_range.stop:
                out = self.current
                self.current += self.step_range.step
                return out
            else:
                raise StopIteration
            
        else:
            if self.current > self.step_range.stop:
                out = self.current
                self.current += self.step_range.step
                return out
            else:
                raise StopIteration

    def __list__(self) -> list:
        """Возвращает список значений объекта итератора с текущего до 
        последнего. После вызова итерация с помощью того же итератора невозможна."""
        out = list()
        while True:
            try: out.append(next(self))
            except StopIteration: return out
        


if __name__ == '__main__':

    cmd = input('Выберите запуск: ' \
            '\n1. Демонстрация StepRange и StepRangeIterator ' \
            '\n2. Проверка предложенных случаев ' \
            '\n3. Практическое расширение\n')
    match cmd:
        case '1':
            print('---Демонстрация StepRange и StepRangeIterator---\n')
            step_range = StepRange(1, 10, 2)
            iterator = iter(step_range)

            print('Экземпляр класса StepRange - step_range: ')
            print(step_range)
            print('Итератор класса StepRange - iterator: ')
            print(iter(step_range))

            print(f'\nВывод вызова list(step_range): {list(step_range)}')

            print('\nПопытка задать нулевой шаг закоммментирована,' \
            '\nт. к. выводит ')
            #step_range = StepRange(1, 10, 0)

            print('\nПопытки задать шаг, противоположный заданным диапазонам ' \
            '\nзакоммментированы, т. к. выводят исключение ValueError')
            #step_range = StepRange(1, 10, -2)
            #step_range = StepRange(10, 1, 2)
            
            print('\nОбъект step_range можно обойти несколько раз:')
            tup1 = tuple(x for x in step_range)
            tup2 = tuple(y for y in step_range)
            
            print(f'Кортеж первого обхода по step_range - tup1: {tup1}')
            print(f'Кортеж второго обхода по step_range - tup2: {tup2}')
            
            print('\nДва независимых итератора одного объекта не влияют друг на друга:')
            sr_iter1 = iter(step_range)
            sr_iter2 = iter(step_range)

            print(f'* Итератор 1 - sr_iter1: {next(sr_iter1)}')
            print(f'* Итератор 2 - sr_iter2: {next(sr_iter2)}')
            print(f'\nЧастично используем sr_iter1 - next(sr_iter1): {next(sr_iter1)}')
            print('\nПроверим независимость итераторов. Для sr_iter1 вызов next будет ' \
            '\nвторым и вернет второй элемент последовательности, для sr_iter2 вызов ' \
            '\nnext будет первым и вернет первый элемент последовательности - результат ' \
            '\nразный:')
            print(f'    * next(sr_iter1): {next(sr_iter1)}    * next(sr_iter2): {next(sr_iter2)}')

            print('\nПопытка выйти за предел последовательности итератором закомментирована,' \
            '\nт. к. выводит исключение StopIteration.')
            next(sr_iter1)
            next(sr_iter1)
            #next(sr_iter1)

            print('-----------------------------------------------------------')

        case '2':
            print('---Проверка предложенных случаев---\n')
            print(f'list(StepRange(0, 5, 1)): {list(StepRange(0, 5, 1))}')
            print(f'list(StepRange(5, 0, -1)): {list(StepRange(5, 0, -1))}')
            print(f'list(StepRange(0, 0, 1)): {list(StepRange(0, 0, 1))}')
            print('Попытка вызвать list(StepRange(0, 5, -1)) закомментирована, ' \
            '\nт. к. выводит исключение ValueError.')
            #list(StepRange(0, 5, -1))

            print('-----------------------------------------------------------')

        case '3':
            print('---Практическое расширение---\n')

            step_range = StepRange(2, 11, 3)

            print('На примере последовательности step_range проверим реализацию ' \
            '\nновых методов.')
            print(f'list(step_range): {list(step_range)}')

            print('\n--Метод __len__()--')
            print(f'len(step_range): {len(step_range)}')
            print(f'len(list(step_range)) == len(step_range): {len(list(step_range)) == len(step_range)}')

            print('\n--Метод __contains__()--')
            print(f'5 in step_range: {5 in step_range}')
            print(f'10 in step_range: {10 in step_range}')

            print('\n--Метод __repr__()--')
            print(f'repr(step_range): {repr(step_range)}')

            print('-----------------------------------------------------------')

        case _:
            pass