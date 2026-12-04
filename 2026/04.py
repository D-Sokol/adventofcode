import sys
from dataclasses import dataclass  # noqa
from typing import *


PART1 = False

COLORS = set("roygbv")

def log(*args, **kwargs):
    return print(*args, file=sys.stderr, **kwargs)


Item = str


def read_input(in_stream) -> Iterator[Item]:
    for line in in_stream:
        line = line.strip()
        if line:
            yield parse(line)


def parse(s: str) -> Item:
    return s


def cost(data: Item) -> int:
    for size in range(1, len(data)):
        for offset in range(size):
            chars = { data[index] for i in range(len(data) // size + 1) if (index := i * size + offset) < len(data) } & COLORS
            if len(chars) > 1:
                log(size, offset, chars)
                break
        else:
            return size

    return len(data)


def main(in_stream: TextIO) -> Any:
    data = list(read_input(in_stream))
    if not PART1:
        data = ["".join(data)]
    return sum(cost(item) for item in data)


if __name__ == '__main__':
    output = main(sys.stdin)
    print(output)
