values = [10, 20, 30]
iterator = iter(values)

print(iterator is values)
print(iter(iterator) is iterator)
print(next(iterator))
print(next(iterator))
print(next(iterator))

try:
    print(next(iterator))
except Exception as err:
    print(f"Unexpected {err=}, {type(err)=}")

class StopperType: pass
Stopper = StopperType()

def consume(iterable) -> list:
    """Собирает элементы iterable, вручную используя iter() и next()."""
    out_list = []
    i = 1
    while not isinstance(i, StopperType):
        out_list.append(i := next(iterable, Stopper))

    return out_list[:-1]

print(consume(iter((1, 2, 3))))
print(consume(iter([1, 2, 3])))
print(consume(iter("123")))
print(consume(iter(range(1, 3 + 1))))
a = iter(range(3 + 1))
next(a)
print(consume(a))

def my_enumerate(iterable, start=0):
    indx = start
    def helper():
        nonlocal indx
        for i in iterable:
            yield (indx, i)
            indx += 1
    return helper()


def my_zip(*iters):
    length = len(iters)
    
    while True:
        out = []
        for i in range(length):
            out.append(next(iters[i], Stopper))
            if isinstance(out[-1], StopperType):
                return
        
        yield out


for i in my_enumerate([1, 2, 3, 'f', '324', [123]]): print(i)
for i in my_enumerate('324'): print(i)
for i in my_enumerate((1, 2, 3)): print(i)
for i in my_enumerate(range(10)): print(i)
for i in my_enumerate((i for i in range(10))): print(i)

print(list(my_zip(iter(range(10)), iter(range(9)), iter(range(7)), iter(range(10)))))

