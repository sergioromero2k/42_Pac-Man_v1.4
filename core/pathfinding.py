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


def bfs_distances(maze: Maze, start: Tile) -> dict[Tile, int]:
    """Returns the walking distance (in steps) from start to every tile."""
    if not maze.is_path(start):
        return {}
    distances = {start: 0}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for neighbor in _neighbors(maze, current):
            if neighbor not in distances:
                distances[neighbor] = distances[current] + 1
                queue.append(neighbor)
    return distances


def reachable_tiles(maze: Maze, start: Tile) -> set[Tile]:
    """Returns every path tile that can be reached from start."""
    return set(bfs_distances(maze, start))


def bfs_path(maze: Maze, start: Tile, goal: Tile) -> list[Tile]:
    """Finds the shortest path between two tiles using BFS."""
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