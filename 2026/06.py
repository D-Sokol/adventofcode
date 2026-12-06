import sys
from dataclasses import dataclass  # noqa
from collections import defaultdict
from typing import *

from numpy.linalg import solve as solve_linear_equations


PART1 = False
DEBUG = True


def log(*args, **kwargs) -> None:
    if DEBUG:
        print(*args, file=sys.stderr, **kwargs)


Item = tuple[int, set[int]]


def read_input(in_stream) -> Iterator[Item]:
    for line in in_stream:
        line = line.strip()
        if line:
            yield parse(line)


def parse(s: str) -> Item:
    source, _, targets = s.partition('-')
    return int(source), {int(t) for t in targets.split(',')}


def get_chain(
        origin: int, direction: int, graph: dict[int, set[int]], allowed: set[int], terminals: set[int]
) -> list[int]:
    seen = {origin}
    path = [origin]
    while direction not in terminals:
        seen.add(direction)
        path.append(direction)
        direction, = (x for x in graph[direction] if x not in seen and x in allowed)
    path.append(direction)
    return path


def get_grid(size_i: int, size_j: int, filler: int = -1) -> list[list[int]]:
    return [[filler for _ in range(size_j)] for _ in range(size_i)]


def find_item(grid: list[list[int]], item: int) -> tuple[int, int]:
    for i, row in enumerate(grid):
        for j, value in enumerate(row):
            if value == item:
                return i, j
    raise ValueError


def main(in_stream: TextIO) -> int | tuple[int, int]:
    data = list(read_input(in_stream))

    graph: dict[int, set[int]] = defaultdict(set)
    for source, targets in data:
        graph[source].update(targets)
        for target in targets:
            graph[target].add(source)

    corners = {s for s, ts in graph.items() if len(ts) == 2}
    log("corners", corners)
    assert len(corners) == 4
    border = {s for s, ts in graph.items() if len(ts) in (2, 3)}
    log("borders", border)
    assert border.issuperset(corners)

    origin = next(iter(corners))
    next_i, next_j = graph[origin]
    log("Origin:", origin, "adj:", next_i, next_j)

    # Get first row and column
    chain_i = get_chain(origin, next_i, graph, border, corners)
    chain_j = get_chain(origin, next_j, graph, border, corners)
    log(chain_i, chain_j)

    size_i = len(chain_i)
    size_j = len(chain_j)
    grid = get_grid(size_i, size_j)
    assert grid
    assert len(grid) == size_i
    assert len(grid[0]) == size_j
    for i, value in enumerate(chain_i):
        grid[i][0] = value
    for j, value in enumerate(chain_j):
        grid[0][j] = value
    assert grid[0][0] == origin

    # Fill the rest grid
    for i in range(1, size_i):
        for j in range(1, size_j):
            observed1 = grid[i-1][j]
            observed2 = grid[i][j-1]
            candidate, = (graph[observed1] & graph[observed2]) - {grid[i-1][j-1]}
            grid[i][j] = candidate
    log(grid)

    if PART1:
        assert len(chain_i) % 2 == 1
        assert len(chain_j) % 2 == 1
        return grid[len(chain_i) // 2][len(chain_j) // 2]
    else:
        i1, j1 = find_item(grid, 1)
        i2, j2 = find_item(grid, 2)
        i3, j3 = find_item(grid, 3)

        c_i, c_j, c_bias = solve_linear_equations(
            [
                [complex(i1), complex(j1), 1.+0j],
                [complex(i2), complex(j2), 1.+0j],
                [complex(i3), complex(j3), 1.+0j],
            ],
            [
                47+30j,
                29+59j,
                56+35j,
            ],
            # [
            #     11+20j,
            #     10+22j,
            #     12+20j,
            # ],
        )

        def coordinates_from_grid_position(i_: int, j_: int) -> complex:
            return c_i * i_ + c_j * j_ + c_bias

        # target = 7
        target = 2026
        result = coordinates_from_grid_position(*find_item(grid, target))
        log("unrounded result", result)
        return round(result.real), round(result.imag)

if __name__ == '__main__':
    output = main(sys.stdin)
    print(output)
