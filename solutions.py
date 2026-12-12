import heapq
import inspect
import sys
from collections import Counter, defaultdict, deque

import math

from santas_bag.grid import get_inbounds
from santas_bag.parse import ints
from santas_bag.utils import get_read_and_solve, get_naughty_or_nice

from classes import Microwave

with open('.env') as f:
    session_ = f.readlines()[0]
naughty_or_nice = get_naughty_or_nice(year=2026, session_id=session_)


delims = {
    2: None,
    5: ' ',
    8: None,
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
    if not part == 1:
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



def day_6(data: list[str], part=1) -> int | str:
    graph = defaultdict(set)
    for d in data:
        v, *edges = map(abs, ints(d))
        for e in edges:
            graph[v].add(e)
            graph[e].add(v)

    corners, perimeter = set(), set()
    for node, edges in graph.items():
        if len(edges) == 2:
            corners.add(node)
        elif len(edges) == 3:
            perimeter.add(node)

    neighbors = {node: set(edges) for node, edges in graph.items()}
    previous_row = []

    def get_next_in_row(nd_, edge_count_, column):
        candidates = {
            n for n in graph[nd_]
            if n in graph
            and len(neighbors[n]) in {edge_count_, edge_count_ - 1}
        }
        if previous_row:
            if column >= len(previous_row):
                return False, True
            candidates &= neighbors[previous_row[column]]
        next_ = next(iter(candidates), False)
        terminate = (
            next_ is False
            or len(neighbors[next_]) == edge_count_ - 1
        )
        return next_, terminate

    current_row, edge_count, grid = next(iter(corners)), 3, []
    while current_row is not False:
        current = current_row
        next_row = next(iter(graph[current_row] & (perimeter | corners) & graph.keys()), False)

        if not previous_row and next_row is not False:
            graph[current_row].remove(next_row)

        row_nodes, terminal = [current], False
        while not terminal:
            nxt, terminal = get_next_in_row(current, edge_count, len(row_nodes))
            if nxt is False:
                break

            del graph[current]
            current = nxt
            row_nodes.append(current)

        del graph[current]
        next_row = next(iter(neighbors[current_row] & graph.keys()), False)
        previous_row = row_nodes
        grid.append(previous_row)
        current_row = next_row
        edge_count = 3 if current_row in corners else 4

    if part == 1:
        return grid[len(grid)//2][len(grid[0])//2]

    target = 2026
    target_y, target_x = [(y, x) for y, row in enumerate(grid) for x, v in enumerate(row) if v == target].pop()
    def is_closer(y_, yi_, x_, xi_: int) -> bool:
        return abs(y_ + yi_ - target_y) < abs(y_ - target_y) or abs(x_ + xi_ - target_x) < abs(x_ - target_x)

    inbounds = get_inbounds(grid)
    corrected_grid = {1: (30, 47), 2: (59, 29), 3: (35, 56)}
    current = min([(y, x, v) for y, row in enumerate(grid) for x, v in enumerate(row) if v in {1, 2, 3}],
                  key=lambda i: abs(i[0] - target_y) + abs(i[1] - target_x))
    y_or, x_or = corrected_grid[current[2]]
    while not current[2] == target:
        y, x, v = current
        for yi, xi in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            new_y, new_x = y + yi, x + xi
            if not inbounds(new_y, new_x) or not is_closer(y, yi, x, xi):
                continue
            y_or -= yi
            x_or += xi
            current = new_y, new_x, grid[new_y][new_x]
            break

    return f'{x_or},{y_or}'


def day_7(data: list[str], part=1) -> str:
    if not part == 1:
        return NotImplemented

    locations, vectors, between = {}, defaultdict(set), defaultdict(set)
    def handle_vector(node_id_, from_, y_, x_):
        if from_ in locations:
            y_from, x_from = locations[from_]
            locations[node_id_] = (y_ + y_from, x_ + x_from)
            return
        vectors[node_id_].add((from_, y_, x_))
        if not part == 1:
            vectors[from_].add((id_, -y_, -x_))


    for entry in data:
        id_ = entry.split()[0]
        if 'between' in entry:
            *_, first, _, second = entry.split()
            between[id_].add((first, second))
        elif 'from' in entry:
            y, x = ints(entry)
            from_id = entry.split()[-1]
            handle_vector(id_, from_id, y, x)
        elif 'at' in entry:
            y, x = ints(entry)
            locations[id_] = (y, x)
        else:
            raise ValueError(f'Unknown entry: {entry}')

    def process_vector(node_id, from_, y_acc, x_acc) -> bool:
        if node_id in locations:
            return True

        if from_id in locations:
            y_, x_ = locations[from_id]
            locations[node_id] = (y_acc + x_, x_acc + y_)
            return True


        if from_ in vectors:
            success = False
            for (next_, dy_, dx_) in [*vectors[from_]]:
                if not (success:=process_vector(from_, next_, dy_, dx_)):
                    continue
                break

            if not success:
                return False

            vectors[from_].remove((next_, dy_, dx_))
            y_, x_ = locations[from_id]
            locations[node_id] = (y_acc + y_, x_acc + x_)
            return True

        return False



    n = 0
    while (vectors or between) and (n:=n+1) < 100:
        print(f'{n=} {len(vectors)=} {len(between)=}')
        for id_, nghbrs in [*vectors.items()]:
            for (from_id, dy, dx) in [*nghbrs]:
                if process_vector(id_, from_id, dy, dx):
                    nghbrs.remove((from_id, dy, dx))
            if not nghbrs:
                del vectors[id_]
            # if from_id not in locations:
            #     continue
            # y, x = locations[from_id]
            # locations[id_] = (y + dy, x + dx)
            # del vectors[id_]

        for id_, edges in [*between.items()]:
            for (frst, scnd) in [*edges]:
                if frst not in locations or scnd not in locations:
                    continue
                fy, fx = locations[frst]
                sy, sx = locations[scnd]
                locations[id_] = ((fy + sy) // 2, (fx + sx) // 2)
                edges.remove((frst, scnd))
            if not edges:
                del between[id_]
        # print()

    if not part == 1:
        print(f'{locations.get("X")=}')
        input('BREAK')

    y, x = locations['SHOVEL']
    return f'{y},{x}'


def _parse_day_8(data: str):
    ret = []
    for line in data.strip().splitlines():
        print(f'{line=}')
        r = line.split(':')[-1].strip()
        ret.append(r)
    return ret[0], int(ret[1]), int(ret[2])


def day_8(data: str, part=1) -> str:
    if not part == 1:
        return NotImplemented

    seed_, start, length = _parse_day_8(data)
    seed, count, subtracted = list(seed_), 0, 1
    while  len(seed) < start + length:
        chunk = seed[count-1:2*count-1]
        seed.extend(chunk[::-1])
        count += 1
    return ''.join(seed[start - 1:start + length - 1])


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