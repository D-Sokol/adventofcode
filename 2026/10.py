import sys
from dataclasses import dataclass  # noqa
from functools import cache
from enum import Enum, auto
from typing import *


PART1 = False
DEBUG = True


def log(*args, **kwargs) -> None:
    if DEBUG:
        print(*args, file=sys.stderr, **kwargs)


class Direction(Enum):
    UP = auto()
    DOWN = auto()
    LEFT = auto()
    RIGHT = auto()

Position = tuple[int, int]
Cell = Literal["#", ".", "@", "S"]
Grid = list[str]

def neighbour_position(i: int, j: int, direction: Direction, size_i: int, size_j: int) -> Position | None:
    i += {Direction.DOWN: 1, Direction.UP: -1}.get(direction, 0)
    j += {Direction.RIGHT: 1, Direction.LEFT: -1}.get(direction, 0)

    if not 0 <= i < size_i:
        return None
    if not 0 <= j < size_j:
        return None

    return i, j


class Item:
    def __init__(self, maze: Grid) -> None:
        self.maze = maze
        self.robots: list[Position] = []
        self.shelters: list[Position] = []
        self.size_i = len(maze)
        assert self.size_i > 0
        self.size_j = len(maze[0])

        for i, row in enumerate(self.maze):
            for j, cell in enumerate(row):
                if cell == "@":
                    self.robots.append((i, j))
                elif cell == "S":
                    self.shelters.append((i, j))

    def solve(self) -> list[int]:
        collected = []
        for robot in self.robots:
            path = self.solve_one(robot)
            assert path
            collected.append(len(path) - 1)  # n_steps = n_tiles - 1
        return collected

    def solve_one(self, robot: Position) -> list[Position] | None:
        path: list[tuple[Position, Position | None]] = [(robot, None)]
        parent_map: dict[Position, Position | None] = {robot: None}
        for tile, parent in path:
            for direction in Direction:
                next_pos = neighbour_position(*tile, direction, self.size_i, self.size_j)
                if next_pos is None or next_pos in parent_map or self[next_pos] == "#":
                    continue
                path.append((next_pos, tile))
                parent_map[next_pos] = tile
                if self[next_pos] == "S":
                    collected = [next_pos]
                    while parent is not None:
                        collected.append(tile)
                        tile, parent = parent, parent_map[parent]
                    assert tile == robot
                    collected.append(tile)
                    collected.reverse()
                    return collected
        return None

    def solve_multiple(self) -> int:
        distances = self.map_distances()

        @cache
        def get_weights(rs: tuple[Position]) -> list[int]:
            return [distances[r] for r in rs]

        queue: list[tuple[tuple[Position, ...], int, list[int]]] = [(tuple(self.robots), 0, get_weights(tuple(self.robots)))]
        history: dict[tuple[Position, ...], int] = {tuple(self.robots): 0}
        for robots, instruction_len, weights in queue:
            instruction_len += 1

            # prev_len = len(queue)

            for direction in Direction:
                next_robots = tuple(
                    pos
                    if (pos := neighbour_position(*robot, direction, self.size_i, self.size_j)) and self[pos] != '#'
                    else robot
                    for robot in robots
                )

                if next_robots == robots:
                    continue

                new_weights = get_weights(next_robots)

                # REJECTS OPTIMAL SOLUTION
                # if all(p2 <= p1 for p1, p2 in zip(weights, new_weights)):
                #     # `direction` is the only one reasonable move, clear branches from other direction and not even check others
                #     log("Force move", direction.name, "after", instruction_len-1, "for", robots)
                #     del queue[prev_len:]
                #     queue.append((next_robots, instruction_len, new_weights))
                #     history[next_robots] = instruction_len
                #     break

                # REJECTS OPTIMAL SOLUTION
                # if sum(new_weights) > sum(weights):
                #     continue

                # REJECTS OPTIMAL SOLUTION
                # if not any(p2 < p1 for p1, p2 in zip(weights, new_weights)):
                #     continue

                # REJECTS OPTIMAL SOLUTION
                # if sum(new_weights) > sum(weights) and all(p2 != p1 for p1, p2 in zip(robots, next_robots)):
                #     continue

                if history.get(next_robots, instruction_len + 1) <= instruction_len:
                    continue
                assert next_robots not in history

                # REJECTS OPTIMAL SOLUTION
                # if any(
                #     prev_len < instruction_len
                #     and all(p0 <= p1 for p0, p1 in zip(get_weights(prev_robots), new_weights))
                #     for prev_robots, prev_len in history.items()
                # ):
                #     continue

                queue.append((next_robots, instruction_len, new_weights))
                history[next_robots] = instruction_len

                if not any(new_weights):  # new_weights = [0, 0, ..., 0]
                    log("result", instruction_len)
                    return instruction_len
        raise ValueError

    def map_distances(self) -> dict[Position, int]:
        distances = {}
        for shelter in self.shelters:
            distances[shelter] = 0
            queue: list[tuple[Position, int]] = [(shelter, 0)]
            for tile, distance in queue:
                distance += 1
                for direction in Direction:
                    next_pos = neighbour_position(*tile, direction, self.size_i, self.size_j)
                    if next_pos is None or self[next_pos] == "#" or distances.get(next_pos, distance + 1) <= distance:
                        continue
                    queue.append((next_pos, distance))
                    distances[next_pos] = distance

        return distances

    def __getitem__(self, item: Position) -> Cell:
        i, j = item
        return cast(Cell, self.maze[i][j])


def read_input(in_stream) -> Iterator[Item]:
    buffer = []
    for line in in_stream:
        line = line.strip()
        if not line and buffer:
            yield parse(buffer)
            buffer = []
        elif line:
            buffer.append(line)
    if buffer:
        yield parse(buffer)


def parse(s: list[str]) -> Item:
    return Item(s)


def main(in_stream: TextIO) -> Any:
    data = list(read_input(in_stream))
    log("mazes", len(data))

    if PART1:
        instruction_counts = [maze.solve() for maze in data]
        log(instruction_counts)
        result = 1
        for count in instruction_counts:
            result *= sum(count)
    else:
        raise TimeoutError
        counts = [maze.solve_multiple() for maze in data]
        log(counts)
        result = 1
        for count in counts:
            result *= count
    return result


if __name__ == '__main__':
    output = main(sys.stdin)
    print(output)
