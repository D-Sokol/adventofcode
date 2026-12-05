import sys
from dataclasses import dataclass  # noqa
from itertools import product
from typing import *


PART1 = False


def log(*args, **kwargs) -> None:
    print(*args, file=sys.stderr, **kwargs)


class Item:
    def apply(self, value: int) -> int:
        raise NotImplementedError

class Digit(Item):
    def __init__(self, value: int):
        self.value = value
        assert value in range(10)

    def apply(self, value: int) -> int:
        return 10 * value + self.value


class Multiply(Item):
    def __init__(self, value: int):
        self.value = value

    def apply(self, value: int) -> int:
        return value * self.value


class Divide(Item):
    def __init__(self, value: int):
        self.value = value

    def apply(self, value: int) -> int:
        return value // self.value


class Replace(Item):
    def __init__(self, value1: int, value2: int):
        self.value1 = str(value1)
        self.value2 = str(value2)

    def apply(self, value: int) -> int:
        return int(str(value).replace(self.value1, self.value2))


class Oct(Item):
    def apply(self, value: int) -> int:
        return int(oct(value).removeprefix("0o"))

assert Oct().apply(123) == 173
assert Oct().apply(173) == 255


class Backspace(Item):
    def apply(self, value: int) -> int:
        return value // 10

assert Backspace().apply(26) == 2
assert Backspace().apply(2) == 0
assert Backspace().apply(0) == 0


def read_input(in_stream) -> Iterator[Item]:
    for line in in_stream:
        line = line.strip()
        if line:
            for button in line.split():
                yield parse(button.strip("[]"))

def parse(s: str) -> Item:
    if s == "bksp":
        return Backspace()
    elif s == "oct":
        return Oct()
    elif '->' in s:
        value1, _, value2 = s.partition('->')
        return Replace(int(value1), int(value2))
    elif s.startswith('/'):
        return Divide(int(s.removeprefix('/')))
    elif s.startswith('*'):
        return Multiply(int(s.removeprefix('*')))
    else:
        return Digit(int(s))


def main(in_stream: TextIO) -> Any:
    data = list(read_input(in_stream))
    log(data)

    reachable: set[int] = set()

    if PART1:
        for sequence in product(data, repeat=3):
            value = 0
            for button in sequence:
                value = button.apply(value)
            reachable.add(value)
    else:
        reachable.add(0)
        updated: set[int] = {0}
        ALLOWED_RANGE: Final[Container[int]] = range(10_000)

        while updated:
            next_updated = set()
            for value in updated:
                for button in data:
                    candidate = button.apply(value)
                    if candidate not in reachable and candidate in ALLOWED_RANGE:
                        next_updated.add(candidate)
                        reachable.add(candidate)
            updated = next_updated


    log(reachable)
    return sum(reachable)


if __name__ == '__main__':
    output = main(sys.stdin)
    print(output)
