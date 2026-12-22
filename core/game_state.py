from enum import Enum, auto
 
from core.config import Config
from core.enums import Direction, GhostMode
from core.maze import Maze
from core.maze_loader import MazeLoader
from core.models.ghost import Ghost
from core.models.pacgum import Pacgum
from core.models.player import Player
from core.pacgum_placer import place_pacgums
 
GHOST_NAMES = ("blinky", "pinky", "inky", "clyde")
MAX_DELTA_TIME = 0.1    # same cap as the entities

class LevelResult(Enum):
    """Tells the engine how the current level stands."""
    PLAYING = auto()
    CLEARED = auto()    # every pacgum was eaten
    GAME_OVER = auto()  # the player lost the last life
    TIME_UP = auto()    # the level time limit ran out


class GameState:
    """Everything that exists in ONE level and the rules between them.
 
    The Player is the only thing that survives from level to level: the
    engine passes the previous level's player to the next GameState.
    """
    def __init__(self,
                 config: Config,
                 level_number: int,
                 player: Player | None = None) -> None:
        """Builds a level: maze, pacgums, ghosts and player placement.
 
        Args:
            config: The validated game configuration.
            level_number: Level to build, starting at 1.
            player: Player carried over from the previous level, or None
                to create a new one (first level).
 
        Raises:
            ValueError: If level_number has no entry in config.levels.
            MazeLoaderError: If the maze generator fails (the engine must
                catch it and show a message).
        """
        if not 1 <= level_number <= len(config.levels):
            raise ValueError(
                f"Level {level_number} is not configured "
                f"({len(config.levels)} levels available)")
        self.config: Config = config
        self.level_number: int = level_number
        self.time_left: float = float(config.level_max_time)
        self.result: LevelResult = LevelResult.PLAYING

        # Level 1 uses the configure seed (reproducible): later ones
        # are random (seed 0)
        seed = config.seed if level_number == 1 else 0
        self.maze: Maze = MazeLoader.generate_maze(
            config.levels[level_number -1], seed
        )

        center = self.maze.get_center_position()
        if player is None:
            player = Player(center, Direction.NONE, "pacman", self.maze,
                            center, config.lives, 0)
        else:
            player.maze_reference = self.maze
        self.player: Player = player
        self.player.respawn_at_maze_center()

        self.pacgums: list[Pacgum] = place_pacgums(
            self.maze, self.player.spawn_position,
            config.points_per_pacgum, config.points_per_super_pacgum)
        self._pacgums_by_pos: dict[tuple[int, int], Pacgum] = {
            pacgum.pos: pacgum for pacgum in self.pacgums}
        self._pacgums_left: int = len(self.pacgums)

        # Ghosts start (and return when eaten) at the four corners.
        corners = self.maze.get_corners()
        self.ghosts: list[Ghost] = [
            Ghost(corners[i], Direction.NONE, GHOST_NAMES[i], self.maze,
                  corners[i], GhostMode.CHASE, i)
            for i in range(4)]

        # ---- queries for the UI -------------------------------------------
    
        def get_remaining_pacgums(self) -> int:
            """Returns how many pacgums are still in the maze."""
            return self._pacgums_left
    
        def is_over(self) -> bool:
            """Returns True once the level has ended (any result)."""
            return self.result != LevelResult.PLAYING

        # ---- input and update ---------------------------------------------