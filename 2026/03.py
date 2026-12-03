import sys
from contextlib import suppress
from dataclasses import dataclass  # noqa
from typing import *


PART1 = False


def log(*args, **kwargs):
    return print(*args, file=sys.stderr, **kwargs)


Item = str
TREE = '#'

def read_input(in_stream) -> Iterator[Item]:
    for line in in_stream:
        line = line.strip()
        if line:
            yield parse(line)


def parse(s: str) -> Item:
    return s


def safe_get(data: list[Item], i: int, j: int) -> str | None:
    if i < 0 or j < 0:
        return None
    with suppress(IndexError):
        return data[i][j]
    return None


def main(in_stream: TextIO) -> Any:
    data = list(read_input(in_stream))
    log(data)

    n, m = len(data), len(data[0])
    total_squares = 0
    if PART1:
        for i in range(n):
            for j in range(m):
                if data[i][j] != TREE:
                    continue

                for size in range(1, min(n - i, m - j)):
                    # log(i, j, size, data[i][j+size] == TREE, data[i+size][j+size] == TREE, data[i+size][j] == TREE)
                    if data[i][j+size] == TREE and data[i+size][j+size] == TREE and data[i+size][j] == TREE:
                        total_squares += 1
    else:
        for i1 in range(n):
            for j1 in range(m):
                if data[i1][j1] != TREE:
                    continue
                for i2 in range(n):
                    for j2 in range(m):
                        if data[i2][j2] != TREE or (i1, j1) == (i2, j2):
                            continue

                        # log((i1, j1), (i2, j2))

                        di = i2 - i1
                        dj = j2 - j1

                        i3, i4 = i1 + dj, i2 + dj
                        j3, j4 = j1 - di, j2 - di

                        # log((i1, j1), (i2, j2), (i3, j3), (i4, j4), safe_get(data, i3, j3), safe_get(data, i4, j4))
                        if safe_get(data, i3, j3) == TREE == safe_get(data, i4, j4):
                            log((i1, j1), (i2, j2), (i3, j3), (i4, j4))
                            total_squares += 1

    assert total_squares % 4 == 0, total_squares
    return total_squares // 4


if __name__ == '__main__':
    output = main(sys.stdin)
    print(output)
