from collections import deque

from core.enums import Direction, DIRECTION_DELTAS
from core.maze import Maze

Tile = tuple[int, int]


def _neighbors(maze: Maze, tile: Tile) -> list[Tile]:
    """Returns the walkable tiles next to the given one."""
    result: list[Tile] = []
    for direction, (dx, dy) in DIRECTION_DELTAS.items():
        if direction == Direction.NONE:
            continue
        neighbor = (tile[0] + dx, tile[1] + dy)
        if maze.is_path(neighbor):
            result.append(neighbor)
    return result


def reachable_tiles(maze: Maze, start: Tile) -> set[Tile]:
    """Returns every path tile that can be reached from start."""
    if not maze.is_path(start):
        return set()
    visited = {start}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for neighbor in _neighbors(maze, current):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return visited


def bfs_path(maze: Maze, start: Tile, goal: Tile) -> list[Tile]:
    """Finds the shortest path between two tiles using BFS.

    Args:
        maze: The level maze.
        start: Tile where the path begins.
        goal: Tile where the path ends.

    Returns:
        The tiles to walk through, excluding start and including goal.
        Empty if start equals goal or if there is no path.
    """
    if start == goal or not maze.is_path(start) or not maze.is_path(goal):
        return []

    came_from: dict[Tile, Tile] = {}
    visited = {start}
    queue = deque([start])

    while queue:
        current = queue.popleft()
        if current == goal:
            break
        for neighbor in _neighbors(maze, current):
            if neighbor not in visited:
                visited.add(neighbor)
                came_from[neighbor] = current
                queue.append(neighbor)

    if goal not in came_from:
        return []

    path: list[Tile] = []
    node = goal
    while node != start:
        path.append(node)
        node = came_from[node]
    path.reverse()
    return path
