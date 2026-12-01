import inspect
import sys

from santas_bag.utils import get_read_and_solve, get_naughty_or_nice

with open('.env') as f:
    session_ = f.readlines()[0]
naughty_or_nice = get_naughty_or_nice(year=2023, session_id=session_)


delims = {}


if __name__ == '__main__':
    testing_ = '-t' in sys.argv[1:] or '-testing' in sys.argv[1:]
    sys_args = [int(i) for i in sys.argv[1:] if i.isnumeric()]
    args_ = sys_args if sys_args else range(1, 26)

    members = inspect.getmembers(inspect.getmodule(inspect.currentframe()))
    funcs = {name: member for name, member in members
             if inspect.isfunction(member)}

    parsers = {name: member for name, member in members
             if inspect.isfunction(member) if name.startswith('parse')}

    read_and_solve_ = get_read_and_solve(2023, session_)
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
