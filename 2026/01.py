import sys
from dataclasses import dataclass  # noqa
from collections import Counter
from typing import *


PART1 = False


def log(*args, **kwargs):
    return print(*args, file=sys.stderr, **kwargs)


Item = int


def read_input(in_stream) -> Iterator[Item]:
    for line in in_stream:
        line = line.strip()
        if line:
            yield parse(line)


def parse(s: str) -> Item:
    return int(s)


def main(in_stream: TextIO) -> Any:
    data = list(read_input(in_stream))

    result = Counter(data)
    if PART1:
        (i1, _), (i2, _), (i3, _) = result.most_common(3)
    else:
        *_, (i1, _), (i2, _), (i3, _) = result.most_common()

    return i1 * i2 * i3


if __name__ == '__main__':
    output = main(sys.stdin)
    print(output)
