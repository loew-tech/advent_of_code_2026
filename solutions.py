import heapq
import inspect
import sys
from collections import Counter

import math
from santas_bag.utils import get_read_and_solve, get_naughty_or_nice

with open('.env') as f:
    session_ = f.readlines()[0]
naughty_or_nice = get_naughty_or_nice(year=2026, session_id=session_)


delims = {2: None}


def day_1(data: list[int], part=1) -> int:
    counter = Counter(data)
    if part == 1:
        return math.prod(int(id_) for id_, _ in Counter(data).most_common(3))

    h = [(count, id_) for id_, count in counter.items()]
    heapq.heapify(h)
    prod = 1
    for _ in range(3):
        _, id_ = heapq.heappop(h)
        prod *= int(id_)
    return prod


def day_2(data: list[str], part=1) -> int:
    space = 'roygbv'
    n = len(space)
    distances = {(c, c2): n if c == c2 else (j - i) if i < j else n - (i - j) for i, c in enumerate(space)
                 for j, c2 in enumerate(space)}

    if not part == 1:
        counter = Counter(data)
        reordered = []
        for curr in 'r' + space[:0:-1]:
            reordered.extend([curr] * counter[curr])
        data = reordered

    current, distance = 'r', 0
    for d in data:
        distance += distances[current, d]
        current = d
    return distance


if __name__ == '__main__':
    testing_ = '-t' in sys.argv[1:] or '-testing' in sys.argv[1:]
    sys_args = [int(i) for i in sys.argv[1:] if i.isnumeric()]
    args_ = sys_args if sys_args else range(1, 26)

    members = inspect.getmembers(inspect.getmodule(inspect.currentframe()))
    funcs = {name: member for name, member in members
             if inspect.isfunction(member)}

    parsers = {name: member for name, member in members
               if inspect.isfunction(member) if name.startswith('parse')}

    read_and_solve_ = get_read_and_solve(2026, session_)
    for i in args_:
        day = f'day_{i}'
        if day not in funcs:
            print(f'{day}() = NotImplemented')
            continue

        def part_1(data):
            return funcs[day](data, part=1)


        def part_2(data):
            return funcs[day](data, part=2)


        res1, res2 = read_and_solve_(i,
                                    part_1,
                                    part_2,
                                    delim=delims.get(i, '\n'),
                                    parse=parsers.get(f'parse_day_{i}'),
                                    testing=testing_)
        print(f'* {day}() = {res1}')
        print(f'* {day}(part=2) = {res2}')