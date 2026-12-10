'''x = range(2,11,3)
print(list(x))
print(len(x))
print(repr(x))
print(repr(iter(x)))

from task_2 import StepRange, StepRangeIterator
help(StepRange)
help(StepRangeIterator)

gen = (x for x in range(10))
print(tuple(gen))

from collections.abc import Iterable, Generator
def take(n: int,
        iterable: Iterable) -> Generator:
    iterator = iter(iterable)
    for i in range(n):
        yield next(iterator)

def drop(n: int,
         iterable: Iterable) -> Generator:
    iterator = iter(iterable)
    length = len(iterable)
    counter = 0
    while counter != n:
        try: 
            next(iterator)
            counter += 1
        except StopIteration:
            return
    for i in range(length - n):
        yield next(iterator)

def batch(iterable: Iterable,
          size: int) -> Generator:
    """Выдает набор кортежей длиной size с элементами итерируемого объекта."""
    if size < 0: raise ValueError('Длина окна не может быть отрицательной.')
    iterator = iter(iterable)
    while True:
        try:
            output = list()    
            for i in range(size):
                output.append(next(iterator))
            yield tuple(output)
            output.clear()
        except StopIteration:
            if output:
                yield tuple(output)
            return


lllist = [1,2,3,4,5,6,7,8,9,10,11,12,13,14]
t = take(5,lllist)
print([x for x in t])
d = drop(5,lllist)
print([i for i in d])
b = batch(lllist,3)
print([i for i in b])'''


from random import randint

'''my_list = [str(randint(-128,128)) for _ in range(60)]
print(my_list)'''

'''from task_3 import processing
test_list = ['11', '-113', '-74', '26', '-63', '97', '117', '-36', '94', '-116', '49', '-126', '-88', '15', '61', '33', '-56', '118', '37', '45', '-32', '127', '-88', '96', '-89', '89', '22', '22', '4', '-125', '95', '2', '-26', '-63', '120', '78', '-86', '-110', '-106', '48', '89', '-4', '76', '72', '8', '115', '-50', '55', '-63', '51', '-54', '-74', '-1', '58', '83', '109', '-51', '-74', '2', '-20']
p = processing(test_list)
print([x for x in p])

a = [1,2,3]
print(a[2:],a[:2])

scary = [randint(-100000,100000) for x in range(100_000)]
with open('input.py','w') as f:
    f.write(str(scary))'''

from task_4 import Submission
from dataclasses import dataclass
puppy = Submission('myid','labaid',1,100)
print(puppy == Submission('myid','labaid',1,100))