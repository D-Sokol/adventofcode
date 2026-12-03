import sys
from dataclasses import dataclass  # noqa
from typing import *


PART1 = False
ROAD = "roygbv"
ROAD_REV: dict[str, int] = {i: c for c, i in enumerate(ROAD)}


def log(*args, **kwargs):
    return print(*args, file=sys.stderr, **kwargs)


Item = str


def read_input(in_stream) -> Iterator[Item]:
    for line in in_stream:
        line = line.strip()
        if line:
            yield from line


def main(in_stream: TextIO) -> Any:
    data = list(read_input(in_stream))

    if not PART1:
        def _index(c: str) -> int:
            base = ROAD.index(c)
            if base == 0:
                base = len(ROAD)
            return base

        data.sort(key=_index, reverse=True)
        log(data)

    cursor = 0
    cycles = 0
    for ch in data:
        next_cursor = ROAD_REV[ch]
        if next_cursor <= cursor:
            cycles += 1
        cursor = next_cursor

    return len(ROAD) * cycles + cursor


if __name__ == '__main__':
    output = main(sys.stdin)
    print(output)
