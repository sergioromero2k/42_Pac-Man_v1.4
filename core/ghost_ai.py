from typing import Callable

from core.enums import Direction, DIRECTION_DELTAS
from core.maze import Maze

Tile = tuple[int, int]

PINKY_LOOKAHEAD = 4         # tiles ahead of the player
INKY_PIVOT_LOOKAHEAD = 2    # tiles ahead of the player, used as a pivot
CLYDE_SHY_DISTANCE = 8      # closer than this, Clyde runs back home
CLYDE_HOME_CORNER = 2       # index in maze.get_corners(): bottom-left


def _ahead(position: Tile, direction: Direction, tiles: int) -> Tile:
    """Returns the tile `tiles` steps from position along direction."""
    dx, dy = DIRECTION_DELTAS[direction]
    return (position[0] + dx * tiles, position[1] + dy * tiles)


def _distance(a: Tile, b: Tile) -> int:
    """Manhattan distance between two tiles."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def blinky_target(maze: Maze, ghost: Tile, player: Tile,
                  player_direction: Direction,
                  blinky: Tile | None) -> Tile:
    """Blinky chases the player directly."""
    return player


def pinky_target(maze: Maze, ghost: Tile, player: Tile,
                 player_direction: Direction,
                 blinky: Tile | None) -> Tile:
    """Pinky ambushes: aims some tiles ahead of the player."""
    return _ahead(player, player_direction, PINKY_LOOKAHEAD)


def inky_target(maze: Maze, ghost: Tile, player: Tile,
                player_direction: Direction,
                blinky: Tile | None) -> Tile:
    """Inky is unpredictable: mirrors Blinky around a pivot.

    The pivot is a couple of tiles ahead of the player; the target is
    the pivot pushed away from Blinky by the same distance.
    """
    if blinky is None:
        return player
    pivot = _ahead(player, player_direction, INKY_PIVOT_LOOKAHEAD)
    return (2 * pivot[0] - blinky[0], 2 * pivot[1] - blinky[1])


def clyde_target(maze: Maze, ghost: Tile, player: Tile,
                 player_direction: Direction,
                 blinky: Tile | None) -> Tile:
    """Clyde is erratic: chases when far, retreats home when close."""
    if _distance(ghost, player) > CLYDE_SHY_DISTANCE:
        return player
    return maze.get_corners()[CLYDE_HOME_CORNER]


TargetFunction = Callable[[Maze, Tile, Tile, Direction, Tile | None], Tile]

CHASE_TARGETS: dict[int, TargetFunction] = {
    0: blinky_target,
    1: pinky_target,
    2: inky_target,
    3: clyde_target,
}


def chase_target(ghost_id: int, maze: Maze, ghost: Tile, player: Tile,
                 player_direction: Direction,
                 blinky: Tile | None) -> Tile:
    """Returns the tile a ghost aims for while chasing.

    The result is always a corridor tile, so BFS can reach it even if the
    ideal target fell on a wall or outside the maze.

    Args:
        ghost_id: 0 Blinky, 1 Pinky, 2 Inky, 3 Clyde (others act as Blinky).
        maze: The level maze.
        ghost: Current tile of this ghost.
        player: Current tile of the player.
        player_direction: Direction the player is facing.
        blinky: Current tile of Blinky (needed by Inky), if known.

    Returns:
        A path tile to use as the chase target.
    """
    strategy = CHASE_TARGETS.get(ghost_id, blinky_target)
    target = strategy(maze, ghost, player, player_direction, blinky)
    if maze.is_path(target):
        return target
    return maze.nearest_path_tile(target)

