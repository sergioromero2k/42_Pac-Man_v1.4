from core.models.entity import Entity
from core.maze import Maze
from core.enums import Direction


class Player(Entity):
    """Represents the user-controlled character."""

    MAX_DELTA_TIME = 0.1    # caps dt so a freeze can't teleport the player
    DEFAULT_SPEED = 8.0     # tiles per second

    def __init__(self,
                 current_position: tuple[int, int],
                 current_direction: Direction,
                 sprite_id: str,
                 maze_reference: Maze,
                 spawn_position: tuple[int, int],
                 remaining_lives: int,
                 total_score: int,
                 speed: float = DEFAULT_SPEED,
                 ) -> None:
        """Initializes the player with its starting stats.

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
            raise ValueError(f"Player speed must be positive, got {speed}")
        self.remaining_lives: int = remaining_lives
        self.total_score: int = total_score
        self.desired_direction: Direction = Direction.NONE
        self.speed: float = speed
        self._time_accumulator: float = 0.0

    def handle_input(self, direction: Direction) -> None:
        """Stores the direction the player intends to move towards."""
        self.desired_direction = direction

    def update(self, delta_time: float) -> None:
        """Advances the player according to the elapsed time.

        Args:
            delta_time: Seconds since the previous update.
        """
        if delta_time <= 0:
            return
        self._time_accumulator += min(delta_time, self.MAX_DELTA_TIME)
        step_time = 1.0 / self.speed
        while self._time_accumulator >= step_time:
            self._time_accumulator -= step_time
            self._step()

    def _step(self) -> None:
        """Moves one tile: tries the desired direction, else keeps going."""
        if (self.desired_direction != Direction.NONE
                and self.move(self.desired_direction)):
            return
        if self.current_direction != Direction.NONE:
            self.move(self.current_direction)

    def lose_life(self) -> None:
        """Decreases the player's remaining lives by one."""
        self.remaining_lives -= 1

    def respawn(self) -> None:
        """Respawns and clears any pending input and accumulated time."""
        super().respawn()
        self.desired_direction = Direction.NONE
        self._time_accumulator = 0.0

    def respawn_at_maze_center(self) -> None:
        """Respawns the player at the center of the current maze."""
        self.spawn_position = self.maze_reference.get_center_position()
        self.respawn()

    def has_lives_remaining(self) -> bool:
        """Returns True if the player still has lives left."""
        return self.remaining_lives > 0

    def add_life(self) -> None:
        """Increases the player's remaining lives by one."""
        self.remaining_lives += 1

    def add_score(self, points: int) -> None:
        """Increases the player's total score by the given amount."""
        self.total_score += points
