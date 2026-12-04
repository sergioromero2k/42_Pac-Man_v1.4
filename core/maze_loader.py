from mazegenerator.mazegenerator import MazeGenerator
from core.maze import Maze

# (bit, dx, dy): the bit marks a wall on that side of a room, and (dx, dy)
# is the offset to the neighbouring tile. The y axis grows downwards.
BIT_DELTAS = [
    (1, 0, -1),     # up
    (2, 1, 0),      # right
    (4, 0, 1),      # down
    (8, -1, 0)      # left
]

CLOSED_ROOM = 15    # 1 + 2 + 4 + 8: walls on every side (the "42" blocks)


class MazeLoaderError(Exception):
    """Raised when the external maze generator fails."""


class MazeLoader:
    """Adapts the external A-Maze-ing package to the project's Maze format."""

    @staticmethod
    def generate_maze(size: tuple[int, int], seed: int) -> Maze:
        """Generates a Maze using the external generator, in our own format.

        Each generator room becomes one tile at odd coordinates, and the
        tiles between rooms are open (path) or closed (wall), so the final
        grid is (2 * width + 1) x (2 * height + 1) tiles.

        Args:
            size: (width, height) in generator rooms.
            seed: Seed for the generator (> 0 for a reproducible maze,
                0 for a random one).

        Returns:
            A Maze with the sets of wall and path tiles.

        Raises:
            MazeLoaderError: If the generator fails or returns a maze
                without corridors.
        """
        try:
            maze_gen = MazeGenerator(size=size, perfect=False, seed=seed)
        except Exception as e:
            raise MazeLoaderError(
                f"Maze generation failed for size {size}: {e}") from e

        original_maze = maze_gen.maze
        room_width, room_height = size

        final_height = room_height * 2 + 1
        final_width = room_width * 2 + 1

        # Start with everything as wall and open only what is walkable.
        walls = {(x, y) for x in range(final_width)
                 for y in range(final_height)}
        paths: set[tuple[int, int]] = set()

        for ry in range(room_height):
            for rx in range(room_width):
                bits = original_maze[ry][rx]
                if bits == CLOSED_ROOM:
                    continue
                cx, cy = 2 * rx + 1, 2 * ry + 1
                paths.add((cx, cy))
                walls.discard((cx, cy))
                for bit, dx, dy in BIT_DELTAS:
                    if not (bits & bit):
                        neighbor = (cx + dx, cy + dy)
                        paths.add(neighbor)
                        walls.discard(neighbor)

        if not paths:
            raise MazeLoaderError(
                f"The generator returned a maze without corridors "
                f"for size {size}.")

        return Maze(walls, paths, final_width, final_height)
