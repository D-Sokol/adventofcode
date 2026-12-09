import sys
from dataclasses import dataclass  # noqa
from enum import Enum, Flag, auto
from typing import *


PART1 = False
DEBUG = True


def log(*args, **kwargs) -> None:
    if DEBUG:
        print(*args, file=sys.stderr, **kwargs)


Cell = Literal["#", ".", "|", "-", "F", "7", "L", "J"]
Item = list[Cell]
Grid = list[list[Cell]]


def read_input(in_stream) -> Iterator[Item]:
    for line in in_stream:
        line = line.strip()
        if line:
            yield parse(line)


def parse(s: str) -> Item:
    # Skip validity checks, as always
    return cast(Item, list(s))


Position = tuple[int, int]

class Direction(Flag):
    UP = auto()
    DOWN = auto()
    LEFT = auto()
    RIGHT = auto()

    def reverse(self) -> "Direction":
        if len(self) != 1:
            raise ValueError

        return {
            Direction.DOWN: Direction.UP,
            Direction.UP: Direction.DOWN,
            Direction.RIGHT: Direction.LEFT,
            Direction.LEFT: Direction.RIGHT,
        }[self]

# Separate alias for better typing
MultiDirection = Direction

# *This* cell may be connected to `other` cell that is in `direction` direction
# if `direction in CONNECTION_MAP[other]`. Note that direction may look reversed
CONNECTION_MAP: dict[Cell, set[Direction]] = {
    "#": set(),
    ".": {Direction.UP, Direction.DOWN, Direction.RIGHT, Direction.LEFT},
    "|": {Direction.UP, Direction.DOWN},
    "-": {Direction.RIGHT, Direction.LEFT},
    "F": {Direction.UP, Direction.LEFT},
    "7": {Direction.UP, Direction.RIGHT},
    "L": {Direction.DOWN, Direction.LEFT},
    "J": {Direction.DOWN, Direction.RIGHT},
}
INVERSED_CONNECTION_MAP: dict[Cell, set[Direction]] = {
    cast(Cell, k): {d.reverse() for d in v}
    for k, v in CONNECTION_MAP.items()
}


# If cell may be connected to these two directions, it must be marked with this symbol
TRACE_RESOLUTION: dict[MultiDirection, Cell] = {
    Direction.RIGHT | Direction.DOWN: "F",
    Direction.LEFT | Direction.DOWN: "7",
    Direction.RIGHT | Direction.UP: "L",
    Direction.LEFT | Direction.UP: "J",
    Direction.LEFT | Direction.RIGHT: "-",
    Direction.UP | Direction.DOWN: "|",
}


def neighbour_position(i: int, j: int, direction: Direction, size_i: int, size_j: int) -> Position | None:
    assert len(direction) == 1
    i += {Direction.DOWN: 1, Direction.UP: -1}.get(direction, 0)
    j += {Direction.RIGHT: 1, Direction.LEFT: -1}.get(direction, 0)

    if not 0 <= i < size_i:
        return None
    if not 0 <= j < size_j:
        return None

    return i, j


TRACE_COST: dict[Cell, int] = {
    "#": 0,
    ".": 0,
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def total_cost(grid: Grid) -> int:
    cost = 0
    for i, row in enumerate(grid):
        for j, cell in enumerate(row):
            cost += TRACE_COST[cell] * (1 + i + 1000 * j)

    return cost


assert total_cost([
    list("F-7"),
    list("|#|"),
    list("L-J"),
]) == 50104


class ConnectionStatus(Enum):
    MUST = auto()
    MUST_NOT = auto()
    POSSIBLE = auto()


def connection_status(data: Grid, i: int, j: int, direction: Direction) -> ConnectionStatus:
    position = neighbour_position(i, j, direction, len(data), len(data[0]))

    if position is None:
        return ConnectionStatus.MUST_NOT

    i, j = position
    neighbour = data[i][j]
    # The only special case, since for other types outcome is clear MUST or MUST NOT
    if neighbour == ".":
        return ConnectionStatus.POSSIBLE
    return ConnectionStatus.MUST if direction in CONNECTION_MAP[data[i][j]] else ConnectionStatus.MUST_NOT


def main(in_stream: TextIO) -> int:
    data: Grid = list(read_input(in_stream))
    log("raw data", data)
    size_i = len(data)
    assert size_i
    size_j = len(data[0])
    assert size_j

    candidates: Iterable[Position] = [
        (i, j)
        for i in range(size_i)
        for j in range(size_j)
    ]

    while candidates:
        new_candidates: set[Position] = set()

        for i, j in candidates:
            if data[i][j] != ".":
                continue

            trace: Cell | None
            connections = {direction: connection_status(data, i, j, direction) for direction in Direction}
            if sum(1 for cs in connections.values() if cs == ConnectionStatus.MUST) == 2:
                d1, d2 = (d for d, cs in connections.items() if cs == ConnectionStatus.MUST)
                trace = TRACE_RESOLUTION[d1 | d2]
            elif sum(1 for cs in connections.values() if cs == ConnectionStatus.MUST_NOT) == 2:
                d1, d2 = (d for d, cs in connections.items() if cs != ConnectionStatus.MUST_NOT)
                trace = TRACE_RESOLUTION[d1 | d2]
            else:
                trace = None

            if trace is not None:
                data[i][j] = trace
                for direction in Direction:
                    position = neighbour_position(i, j, direction, size_i, size_j)
                    if position is not None:
                        new_candidates.add(position)

        candidates = new_candidates
        log("Step", data)
        log("candidates", candidates)

    log("part 1 completed")

    if not PART1:
        graph = convert_to_graph(data)
        cycle = find_hamiltonian_cycle(graph)
        new_connections = collect_cycle_directions(cycle)
        for (i, j), dirs in new_connections.items():
            data[i][j] = TRACE_RESOLUTION[dirs]

    return total_cost(data)


@dataclass
class Edge:
    first: Position
    second: Position
    direction: Direction
    """First move from `first` on this chain is `direction`"""
    inverse_direction: Direction
    """First move from `second` on this chain is `inverse_direction`"""
    required: bool = False
    """Whether the connection is not a single move to an adjacent cell"""


Graph = dict[Position, list[Edge]]


def convert_to_graph(grid: Grid) -> Graph:
    result: Graph = {}
    for i, row in enumerate(grid):
        for j, cell in enumerate(row):
            if cell != ".":
                continue

            edges: list[Edge]
            result[(i, j)] = edges = []
            for direction in Direction:
                pos2 = neighbour_position(i, j, direction, len(grid), len(row))
                if pos2 is None:
                    continue
                i2, j2 = pos2
                if direction not in CONNECTION_MAP[grid[i2][j2]]:
                    continue
                if grid[i2][j2] != ".":
                    (i2, j2), last_chain_direction = trace_chain(grid, i2, j2, direction)
                    inverse_direction = last_chain_direction.reverse()
                    required = True
                else:
                    inverse_direction = direction.reverse()
                    required = False

                edges.append(Edge((i, j), (i2, j2), direction, inverse_direction, required=required))

    # Early clear subtours
    log("nodes", len(result), "edges", sum(map(len, result.values())))
    for node, edges in result.items():
        required_edges = [e for e in edges if e.required]
        if not required_edges:
            continue
        assert len(required_edges) == 1
        edge, = required_edges
        edges = [e for e in edges if e.second != edge.second or e is edge]
        result[node] = edges
    log("nodes", len(result), "edges", sum(map(len, result.values())))

    return result


def trace_chain(grid: Grid, i: int, j: int, next_direction: Direction) -> tuple[Position, Direction]:
    size_i, size_j = len(grid), len(grid[0])
    forbidden_direction = next_direction.reverse()
    while grid[i][j] != ".":
        next_direction, = (
            d
            for d in INVERSED_CONNECTION_MAP[grid[i][j]]
            if (
                d != forbidden_direction
                and connection_status(grid, i, j, d) != ConnectionStatus.MUST_NOT
            )
        )
        forbidden_direction = next_direction.reverse()
        # ConnectionStatus check for next_direction guarantees that `neighbour_position` does not return None here
        i, j = cast(Position, neighbour_position(i, j, next_direction, size_i, size_j))

    return (i, j), next_direction


def find_hamiltonian_cycle(graph: Graph) -> list[tuple[Position, Edge]]:
    assert graph
    first_node, _ = next(iter(graph.items()))
    nodes_with_required: set[Position] = {node for node, edges in graph.items() if any(e.required for e in edges)}

    path: list[tuple[Position, Edge]] = []
    visited = {first_node}

    def util(node) -> list[tuple[Position, Edge]] | None:
        if len(path) + 1 == len(graph):
            must_be_required = first_node in nodes_with_required and not path[0][1].required
            for edge in graph[node]:
                if edge.second == first_node and (edge.required or not must_be_required):
                    path.append((node, edge))
                    return path
            return None

        visited.add(node)
        if not check_connected(graph, visited):
            visited.remove(node)
            return None

        for edge in graph[node]:
            if edge.second in visited:
                continue
            # Note: this check always skips `first_node`, so it is checked separately in the end
            if path and node in nodes_with_required and not edge.required and not path[-1][1].required:
                continue
            path.append((node, edge))
            result = util(edge.second)
            if result is not None:
                return result
            path.pop()

        visited.remove(node)
        return None

    result = util(first_node)
    assert result is not None
    return result


def check_connected(graph: Graph, forbidden: set[Position]) -> bool:
    start_node = next(node for node in graph if node not in forbidden)
    nodes = [start_node]
    seen = {start_node}
    for node in nodes:
        for edge in graph[node]:
            if edge.second in forbidden or edge.second in seen:
                continue
            nodes.append(edge.second)
            seen.add(edge.second)
    assert len(seen) + len(forbidden) <= len(graph)
    return len(seen) + len(forbidden) == len(graph)


def collect_cycle_directions(cycle: list[tuple[Position, Edge]]) -> dict[Position, MultiDirection]:
    result = {point: MultiDirection(0) for point, _ in cycle}
    for _, edge in cycle:
        assert _ == edge.first
        result[edge.first] |= edge.direction
        result[edge.second] |= edge.inverse_direction
    return result


if __name__ == '__main__':
    sys.setrecursionlimit(2000)
    output = main(sys.stdin)
    print(output)
