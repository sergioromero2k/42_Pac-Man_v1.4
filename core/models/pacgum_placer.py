from core.maze import Maze
from core.models.pacgum import Pacgum


def place_pacgums(maze: Maze,
                  player_spawn: tuple[int, int],
                  points_normal: int,
                  points_super: int) -> list[Pacgum]:
    """Fills the maze with pacgums.

    Super-pacgums go to the four corners (nearest path tile) and normal
    pacgums to every other corridor tile, except the player's spawn.

    Args:
        maze: The level maze.
        player_spawn: Tile where the player starts (left empty).
        points_normal: Score of a normal pacgum.
        points_super: Score of a super-pacgum.

    Returns:
        All pacgums, super ones first, in a deterministic order.
    """
    super_tiles = {c for c in maze.get_corners() if c != player_spawn}
    normal_tiles = maze.paths - super_tiles - {player_spawn}

    pacgums = [Pacgum(pos, points_super, True)
               for pos in sorted(super_tiles)]
    pacgums += [Pacgum(pos, points_normal, False)
                for pos in sorted(normal_tiles)]
    return pacgums