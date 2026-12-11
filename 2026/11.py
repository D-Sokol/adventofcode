import bisect
import re
import sys
from dataclasses import dataclass  # noqa
from functools import total_ordering
from typing import *

import tqdm

PART1 = False
DEBUG = True


def log(*args, **kwargs) -> None:
    if DEBUG:
        print(*args, file=sys.stderr, **kwargs)


@total_ordering
class PlusInf:
    def __lt__(self, other: "int | PlusInf | MinusInf") -> bool:
        return False

    def __eq__(self, other) -> bool:
        return isinstance(other, PlusInf)

    def __neg__(self):
        return MinusInf()

    def __repr__(self) -> str:
        return "+inf"

    def __add__(self, other):
        return self


@total_ordering
class MinusInf:
    def __lt__(self, other: "int | PlusInf | MinusInf") -> bool:
        return True

    def __eq__(self, other) -> bool:
        return isinstance(other, MinusInf)

    def __neg__(self):
        return PlusInf()

    def __repr__(self) -> str:
        return "-inf"

    def __add__(self, other):
        return self

Number = int | PlusInf | MinusInf


class Range:
    def __init__(self, low: Number, high: Number):
        self.low = low
        self.high = high
        assert high > low

    def __contains__(self, item: int) -> bool:
        return self.low <= item < self.high

    def __repr__(self) -> str:
        return f"[{self.low}, {self.high})"


@dataclass
class LinearPart:
    range: Range
    slope: int
    intercept: int

    def shift(self, negate: bool, offset: int) -> "LinearPart":
        return LinearPart(
            self.range,
            -self.slope if negate else self.slope,
            (-self.intercept if negate else self.intercept) + offset,
        )

    def __call__(self, value: int) -> int:
        return self.slope * value + self.intercept

    def values(self) -> Range:
        assert self.slope in (-1, +1)
        if self.slope == 1:
            return Range(self.range.low + self.intercept, self.range.high + self.intercept)
        return Range(-(self.range.high + -1) + self.intercept, -self.range.low + self.intercept + 1)

    def reverse(self, value: int) -> int:
        assert self.slope in (-1, +1)
        origin = (value - self.intercept) * self.slope  # '*' instead of '//' because slope is always +1 or -1
        return origin

    def has_value(self, value: int) -> bool:
        return self.reverse(value) in self.range


class PartialLinearFunction:
    def __init__(self, parts: list[LinearPart]):
        self.parts = parts
        # for p1, p2 in zip(parts, parts[1:]):
        #     assert p1.range.high == p2.range.low

    def count_values(self, value: int) -> int:
        return sum(1 for part in self.parts if part.has_value(value))

    def count_values_bulk(self, values: list[int]) -> int:
        result = 0
        for part in tqdm.tqdm(self.parts):
            part_values = part.values()
            infinite_low = not isinstance(part_values.low, int)
            infinite_high = not isinstance(part_values.high, int)
            if infinite_low and infinite_high:
                result += len(values)
                continue
            n_left = bisect.bisect_left(values, cast(int, part_values.low)) if not infinite_low else 0
            n_right = bisect.bisect_left(values, cast(int, part_values.high)) if not infinite_high else len(values)
            result += n_right - n_left

        return result

    def __call__(self, x: int) -> int | None:
        for part in self.parts:
            if x in part.range:
                return part.slope * x + part.intercept
        return None


class Item:
    def __init__(self, neg: bool, offset: int, condition_ge: bool | None = None, condition_value: int | None = None):
        self.neg = neg
        self.offset = offset
        self.condition_ge = condition_ge
        self.condition_value = condition_value
        assert (condition_ge is None) == (condition_value is None)

    def _condition(self, value: Number) -> bool:
        if self.condition_ge is None:
            return True
        assert self.condition_value is not None
        if self.condition_ge:
            return value > self.condition_value
        return value < self.condition_value

    def apply_to_number(self, value: int) -> int:
        if not self._condition(value):
            return value

        if self.neg:
            value = -value

        return value + self.offset

    def _apply_to_lp(self, part: LinearPart) -> list[LinearPart]:
        values = part.values()
        if self._condition(values.low) and self._condition(values.high + -1):
            # Instruction applies for all numbers in range
            part = part.shift(self.neg, self.offset)
            return [part]

        assert self.condition_value is not None

        if not self._condition(values.low) and not self._condition(values.high + -1):
            # Instruction does not apply for all numbers in range
            return [part]

        split_point = part.reverse(self.condition_value)
        # assert split_point in part.range and split_point - 1 in part.range

        if self.condition_ge and part.slope > 0:
            split_point += 1
        elif not self.condition_ge and part.slope < 0:
            split_point += 1

        range1 = Range(part.range.low, split_point)
        range2 = Range(split_point, part.range.high)
        if self.condition_ge == (part.slope > 0):
            return [
                LinearPart(range1, part.slope, part.intercept),
                LinearPart(range2, part.slope, part.intercept).shift(self.neg, self.offset),
            ]
        else:
            return [
                LinearPart(range1, part.slope, part.intercept).shift(self.neg, self.offset),
                LinearPart(range2, part.slope, part.intercept),
            ]

    def apply_to_plf(self, func: PartialLinearFunction) -> PartialLinearFunction:
        return PartialLinearFunction([
            subpart
            for part in func.parts
            for subpart in self._apply_to_lp(part)
        ])

    def successors(self, result: int) -> list[int]:
        succ1 = (result - self.offset)
        if self.neg:
            succ1 = -succ1

        successors = []
        if self._condition(succ1):
            successors.append(succ1)

        if not self._condition(result):
            successors.append(result)

        assert all(self.apply_to_number(s) == result for s in successors)
        return successors

    def __repr__(self) -> str:
        return (
            f"{'-' if self.neg else '+'}x {self.offset:+d} if "
            f"{'True' if self.condition_ge is None else '>' if self.condition_ge else '<'} "
            f"{self.condition_value if self.condition_value is not None else ''}"
        )


def combine(item1: Item, item2: Item) -> Item:
    if item1.condition_ge or item2.condition_ge:
        raise ValueError
    return Item(
        neg=item1.neg ^ item2.neg,
        offset=(-item1.offset if item2.neg else item1.offset) + item2.offset,
        condition_ge=item1.condition_ge,
        condition_value=item1.condition_value,
    )


def combine_multiple(items: list[Item]) -> list[Item]:
    result = []
    buffer: Item | None = None
    for item in items:
        if item.condition_ge is not None:
            if buffer:
                result.append(buffer)
                buffer = None
            result.append(item)
        elif buffer:
            buffer = combine(buffer, item)
        else:
            buffer = item

    if buffer:
        result.append(buffer)

    return result


def read_input(in_stream) -> Iterator[Item]:
    for line in in_stream:
        line = line.strip()
        if line:
            yield parse(line)


PARSE_RE = re.compile(r"acc = (?:acc \+ ([-+]?\d+)|([-+]?\d+) - acc)(?: if acc ([<>]) ([-+]?\d+))?")

def parse(s: str) -> Item:
    match = PARSE_RE.fullmatch(s)
    if not match:
        raise ValueError

    offset_pos, offset_neg, sign, value = match.groups()

    assert (offset_neg is None) != (offset_pos is None)
    assert (sign is None) == (value is None)

    return Item(
        neg=offset_pos is None,
        offset=int(offset_pos or offset_neg),
        condition_ge=sign == ">" if sign is not None else None,
        condition_value=int(value) if value is not None else None,
    )


def main(in_stream: TextIO) -> int:
    data = list(read_input(in_stream))

    data = combine_multiple(data)

    if PART1:
        acc = 2026
        for item in data:
            acc = item.apply_to_number(acc)
        return acc
    else:
        MAGIC_SPLIT = 73  # Empirical
        data_func = data[:MAGIC_SPLIT]
        data_succ = data[MAGIC_SPLIT:]

        universal_range = Range(MinusInf(), PlusInf())
        func = PartialLinearFunction([LinearPart(universal_range, 1, 0)])
        for i, item in enumerate(data_func):
            log("Step", i, "/", len(data_func), "parts:", len(func.parts))
            func = item.apply_to_plf(func)
        # return func.count_values(2026)

        succ = {2026}
        for i, item in enumerate(reversed(data_succ)):
            succ = {
                number
                for target in succ
                for number in item.successors(target)
            }
            log("Step", i, "/", len(data_succ), "numbers", len(succ))

        succ_sorted = sorted(succ)

        return func.count_values_bulk(succ_sorted)



if __name__ == '__main__':
    output = main(sys.stdin)
    print(output)
