import sys
from dataclasses import dataclass  # noqa
from itertools import count
from functools import cache
from typing import *


PART1 = False
DEBUG = True


def log(*args, **kwargs) -> None:
    if DEBUG:
        print(*args, file=sys.stderr, **kwargs)


Item = str


def read_input(in_stream) -> Iterator[Item]:
    for line in in_stream:
        line = line.strip()
        if line:
            yield parse(line)


def parse(s: str) -> Item:
    return s


@cache
def get_char(seed: str, index: int) -> str:
    if index < len(seed):
        return seed[index]

    index -= len(seed)
    assert index >= 0

    # may be optimized to O(1), but fast enough even for 2nd part
    # group: minimal number such that `1 + 2 + ... + group > index`
    # index: updated to `index - (1 + 2  + ... + (group-1))`, `0 <= index < group`
    group: int = 0
    for group in count(1):
        if index < group:
            break
        index -= group

    return get_char(seed, 2 * group - 2 - index)


def main(in_stream: TextIO) -> str:
    seed, start_raw, length_raw = list(read_input(in_stream))

    seed = seed.removeprefix("Seed: ")
    start = int(start_raw.removeprefix("Password start: ")) - 1  # convert to 0-based
    if not PART1:
        start += 100_000_000_000_000
    length = int(length_raw.removeprefix("Password length: "))

    result = "".join(get_char(seed, index) for index in range(start, start + length))

    return result


if __name__ == '__main__':
    output = main(sys.stdin)
    print(output)
