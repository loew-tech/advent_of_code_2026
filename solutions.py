import heapq
import inspect
import sys
from collections import Counter, defaultdict

import math

from santas_bag.grid import get_inbounds
from santas_bag.utils import get_read_and_solve, get_naughty_or_nice

from classes import Microwave

with open('.env') as f:
    session_ = f.readlines()[0]
naughty_or_nice = get_naughty_or_nice(year=2026, session_id=session_)


delims = {
    2: None,
    5: ' '
}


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
        counter, dist_ = Counter(data), 1
        for curr in 'r' + space[:0:-1]:
            dist_ += (6 * (counter[curr] - 1)) + 5
        return dist_

    current, distance = 'r', 0
    for d in data:
        distance += distances[current, d]
        current = d
    return distance


def day_3(data: list[str], part=1) -> int:
    return day_3_part1(data) if part == 1 else day_3_part2(data)

def day_3_part1(data: list[str]) -> int:
    trees, squares_count = defaultdict(set), 0

    def is_square(y_, x_, delta_: int) -> bool:
        return {x_, x_ + delta_} <= trees[y_ + delta_]

    for y, row in enumerate(data):
        for x, c in enumerate(row):
            if c == '.':
                continue

            for xn in trees[y]:
                delta = xn - x
                squares_count += is_square(y, x, delta)
            trees[y].add(x)

    return squares_count


def day_3_part2(data: list[str]) -> int:
    trees, squares_count = defaultdict(set), 0
    inbounds = get_inbounds(data)

    for y, row in enumerate(data):
        for x, c in enumerate(row):
            if c == '.':
                continue
            for yy in range(y, -1, -1):
                for xx in trees[yy]:
                    delta_y, delta_x = yy - y, xx - x
                    yl, xl = yy + delta_x, xx - delta_y
                    if not inbounds(yl, xl) or data[yl][xl] == '.':
                        continue
                    delta_y *= -1
                    delta_x *= -1
                    xl, yl = xl + delta_x, yl + delta_y
                    squares_count += inbounds(yl, xl) and data[yl][xl] == '#'
            trees[y].add(x)
    return squares_count // 2


def day_4(data: list[str], part=1) -> int:
    return day_4_solve(data) if part == 1 else day_4_solve([''.join(data)])


def day_4_solve(data: list[str]) -> int:
    def solve(instruction: str) -> int:
        known = {(i, c) for i, c in enumerate(instruction) if not c == '?'}
        for n in range(1, len(instruction) + 1):
            colors = {}
            for i, c in known:
                if (slot := i % n) in colors and not colors[slot] == c:
                    break
                colors[slot] = c
            else:
                return n
        return 0

    return sum(solve(entry) for entry in data)


def day_5(data: list[str], part=1) -> int:
    if part == 1:
        return NotImplemented

    microwave, unique = Microwave(), {0}
    for i, btn1 in enumerate(data):
        for j, btn2 in enumerate(data):
            for k, btn3 in enumerate(data):
                for b in (btn1, btn2, btn3):
                    microwave.press_button(b)
                unique.add(microwave.display)
                microwave.reset()

    return sum(unique)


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