import sys
from dataclasses import dataclass  # noqa
from typing import *

import numpy as np

PART1 = False
DEBUG = True


def log(*args, **kwargs) -> None:
    if DEBUG:
        print(*args, file=sys.stderr, **kwargs)


class BaseItem:
    def prerequisites(self) -> set[str]:
        raise NotImplementedError

    def resolve_position(self, known: dict[str, "BaseItem"]) -> tuple[float, float]:
        raise NotImplementedError


class Location(BaseItem):
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y

    def prerequisites(self) -> set[str]:
        return set()

    def resolve_position(self, known: dict[str, BaseItem]) -> tuple[float, float]:
        return self.x, self.y


class Relative(BaseItem):
    def __init__(self, dx: int, dy: int, base: str):
        self.dx = dx
        self.dy = dy
        self.base = base

    def prerequisites(self) -> set[str]:
        return {self.base}

    def resolve_position(self, known: dict[str, BaseItem]) -> tuple[float, float]:
        x, y = known[self.base].resolve_position(known)
        return x + self.dx, y + self.dy


class Middlepoint(BaseItem):
    def __init__(self, base1: str, base2: str):
        self.base1 = base1
        self.base2 = base2

    def prerequisites(self) -> set[str]:
        return {self.base1, self.base2}

    def resolve_position(self, known: dict[str, BaseItem]) -> tuple[float, float]:
        x1, y1 = known[self.base1].resolve_position(known)
        x2, y2 = known[self.base2].resolve_position(known)
        return (x1 + x2) / 2, (y1 + y2) / 2


Item = tuple[str, BaseItem]


def read_input(in_stream) -> Iterator[Item]:
    for line in in_stream:
        line = line.strip()
        if line:
            yield parse(line)


def parse(s: str) -> Item:
    label, rule = s.split(" is ")

    if rule.startswith("at "):
        x, y = map(int, rule.removeprefix("at ").split(","))
        return label, Location(x, y)

    if rule.startswith("between "):
        base1, base2 = rule.removeprefix("between ").split(" and ")
        return label, Middlepoint(base1, base2)

    if " from " in rule:
        offset, base = rule.split(" from ")
        x, y = map(int, offset.split(","))
        return label, Relative(x, y, base)

    raise ValueError("bad format")


def main(in_stream: TextIO) -> Any:
    data = list(read_input(in_stream))

    if PART1:
        known = dict(data)
        log(len(data), len(known))
        target = "SHOVEL"
        result = known[target].resolve_position(known)
        return result
    else:
        all_names = sorted({name for name, _ in data} | {name for _, it in data for name in it.prerequisites()})
        name_to_id = {name: i for i, name in enumerate(all_names)}

        matrix = np.zeros(( len(data), len(all_names) ), dtype=np.complex64)
        values = np.zeros(len(data), dtype=np.complex64)
        for i, (name, rule) in enumerate(data):
            name_idx = name_to_id[name]
            if isinstance(rule, Location):
                matrix[i, name_idx] = 1
                values[i] = complex(rule.x, rule.y)
            elif isinstance(rule, Relative):
                base_idx = name_to_id[rule.base]
                matrix[i, name_idx] = 1
                matrix[i, base_idx] = -1
                values[i] = complex(rule.dx, rule.dy)
            elif isinstance(rule, Middlepoint):
                base_idx1 = name_to_id[rule.base1]
                base_idx2 = name_to_id[rule.base2]
                matrix[i, name_idx] = 2
                matrix[i, base_idx1] = -1
                matrix[i, base_idx2] = -1
            else:
                raise TypeError

        solution, _, _, _ = np.linalg.lstsq(matrix, values)

        result = complex(solution[name_to_id["X"]])
        return result.real, result.imag

if __name__ == '__main__':
    output = main(sys.stdin)
    print(output)
