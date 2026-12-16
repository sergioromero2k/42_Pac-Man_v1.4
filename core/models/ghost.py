from core.models.entity import Entity
from core.maze import Maze
from core.enums import Direction, GhostMode, DIRECTION_DELTAS
from core.pathfinding import bfs_path
from core.ghost_ai import chase_target


class Ghost(Entity):
    """Represents an enemy ghost with autonomous chase/flee behavior."""

    MAX_DELTA_TIME = 0.1    # same cap as the player
    DEFAULT_SPEED = 7.0     # tiles per second (slower than the player)

    def __init__(self,
                 current_position: tuple[int, int],
                 current_direction: Direction,
                 sprite_id: str,
                 maze_reference: Maze,
                 spawn_position: tuple[int, int],
                 current_mode: GhostMode,
                 ghost_id: int,
                 speed: float = DEFAULT_SPEED,
                 ) -> None:
        """Initializes the ghost with its starting mode and identity.

        Args:
            ghost_id: 0 Blinky, 1 Pinky, 2 Inky, 3 Clyde.

        Raises:
            ValueError: If speed is not positive.
        """
        super().__init__(
            current_position,
            current_direction,
            sprite_id,
            maze_reference,
            spawn_position
        )
        if speed <= 0:
            raise ValueError(f"Ghost speed must be positive, got {speed}")
        self.current_mode: GhostMode = current_mode
        self.ghost_id: int = ghost_id
        self.target_position: tuple[int, int] = spawn_position
        self.speed: float = speed
        self._time_accumulator: float = 0.0

    def update(self,
               delta_time: float,
               player_position: tuple[int, int],
               player_direction: Direction = Direction.NONE,
               blinky_position: tuple[int, int] | None = None) -> None:
        """Advances the ghost according to the elapsed time.

        Args:
            delta_time: Seconds since the previous update.
            player_position: Tile where the player currently is.
            player_direction: Direction the player is facing.
            blinky_position: Tile where Blinky is (used by Inky).
        """
        if delta_time <= 0:
            return
        self._time_accumulator += min(delta_time, self.MAX_DELTA_TIME)
        step_time = 1.0 / self.speed
        while self._time_accumulator >= step_time:
            self._time_accumulator -= step_time
            direction = self.get_next_move(
                player_position, player_direction, blinky_position)
            if direction != Direction.NONE:
                self.move(direction)

    def get_next_move(self,
                      player_position: tuple[int, int],
                      player_direction: Direction = Direction.NONE,
                      blinky_position: tuple[int, int] | None = None
                      ) -> Direction:
        """Calculates the next direction to move based on the current mode.

        Chasing uses this ghost's own target tile (see ghost_ai) and BFS;
        returning home (EATEN) also uses BFS; frightened ghosts flee.
        """
        if self.current_mode == GhostMode.FRIGHTENED:
            self.target_position = player_position
            return self._flee_direction()

        if self.current_mode == GhostMode.EATEN:
            self.target_position = self.spawn_position
        else:
            self.target_position = chase_target(
                self.ghost_id, self.maze_reference, self.current_position,
                player_position, player_direction, blinky_position)
        return self._direction_towards(self.target_position)

    def _direction_towards(self, target: tuple[int, int]) -> Direction:
        """Returns the first step of the shortest path to the target."""
        path = bfs_path(self.maze_reference, self.current_position, target)
        if not path:
            return Direction.NONE
        step = (path[0][0] - self.current_position[0],
                path[0][1] - self.current_position[1])
        for direction, delta in DIRECTION_DELTAS.items():
            if direction != Direction.NONE and delta == step:
                return direction
        return Direction.NONE

    def _flee_direction(self) -> Direction:
        """Returns the direction that gets farthest from the target."""
        best_direction = Direction.NONE
        best_distance = -1
        for direction, (dx, dy) in DIRECTION_DELTAS.items():
            if direction == Direction.NONE:
                continue
            next_position = (
                self.current_position[0] + dx, self.current_position[1] + dy)
            if not self.maze_reference.is_path(next_position):
                continue
            distance = (
                abs(next_position[0] - self.target_position[0])
                + abs(next_position[1] - self.target_position[1])
            )
            if distance > best_distance:
                best_distance = distance
                best_direction = direction
        return best_direction

    def change_mode(self, new_mode: GhostMode) -> None:
        """Changes the ghost's current behavior mode."""
        self.current_mode = new_mode

    def respawn(self) -> None:
        """Resets the ghost to its spawn point and returns it to chase mode."""
        super().respawn()
        self.current_mode = GhostMode.CHASE
        self._time_accumulator = 0.0