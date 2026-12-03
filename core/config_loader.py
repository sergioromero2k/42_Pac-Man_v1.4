import json
from core.config import Config
from typing import Any


# Defaults value
DEFAULT_LIVES = 3
DEFAULT_POINTS_PER_PACGUM = 10
DEFAULT_POINTS_PER_SUPER_PACGUM = 50
DEFAULT_POINTS_PER_GHOST = 200
DEFAULT_SEED = 42
DEFAULT_LEVEL_MAX_TIME = 90
DEFAULT_LEVELS = [(20, 10)] * 10
DEFAULT_HIGHSCORE_FILENAME = "data/highscore.json"

# Max y Min
MIN_LIVES, MAX_LIVES = 1, 99
MIN_POINTS, MAX_POINTS = 0, 100_000
MIN_SEED, MAX_SEED = 1, 2_147_483_647
MIN_LEVEL_TIME, MAX_LEVEL_TIME = 1, 3_600
MIN_LEVEL_SIZE, MAX_LEVEL_SIZE = 5, 50
MAX_LEVELS = 100
MAX_FILENAME_LENGTH = 255
MAX_FILE_SIZE = 1_000_000


def _warn(message: str) -> None:
    """Prints a configuration warning."""
    print(f"[Warning] {message}")


class ConfigLoader:
    """Loads and validates the game configuration from a JSON file.

    It never raises: any problem is reported with a warning and replaced
    by a safe default value, so a bad config file cannot stop the game.
    """

    @staticmethod
    def _default_config() -> Config:
        """Returns a Config built entirely from safe default values."""
        return Config(
            lives=DEFAULT_LIVES,
            points_per_pacgum=DEFAULT_POINTS_PER_PACGUM,
            points_per_super_pacgum=DEFAULT_POINTS_PER_SUPER_PACGUM,
            points_per_ghost=DEFAULT_POINTS_PER_GHOST,
            seed=DEFAULT_SEED,
            level_max_time=DEFAULT_LEVEL_MAX_TIME,
            levels=list(DEFAULT_LEVELS),
            highscore_filename=DEFAULT_HIGHSCORE_FILENAME
        )

    @staticmethod
    def _get_int(
        data: dict[str, Any], key: str, default: int,
        minimum: int, maximum: int
    ) -> int:
        """Returns data[key] if it is an int in [minimum, maximum].

        Args:
            data: The parsed JSON object.
            key: The key to read.
            default: Value used when the key is missing or invalid.
            minimum: Smallest accepted value.
            maximum: Largest accepted value.

        Returns:
            The valid value, or the default.
        """
        if key not in data:
            _warn(f"Missing key '{key}'. Using default: {default}")
            return default
        value = data[key]
        if isinstance(value, bool) or not isinstance(value, int):
            _warn(f"'{key}' must be an integer, got {value!r}. "
                  f"Using default: {default}")
            return default
        if not minimum <= value <= maximum:
            _warn(f"'{key}' must be between {minimum} and {maximum}, "
                  f"got {value}. Using default: {default}")
            return default
        return value

    @staticmethod
    def _get_str(data: dict[str, Any], key: str, default: str) -> str:
        """Returns data[key] if it is a usable file name, else default."""
        if key not in data:
            _warn(f"Missing key '{key}'. Using default: {default}")
            return default
        value = data[key]
        if (
            not isinstance(value, str)
            or not value.strip()
            or len(value) > MAX_FILENAME_LENGTH
            or "\0" in value
        ):
            _warn(f"'{key}' must be a non-empty file name of at most "
                  f"{MAX_FILENAME_LENGTH} characters. "
                  f"Using default: {default}")
            return default
        return value

    @staticmethod
    def _parse_level(level: Any) -> tuple[int, int] | None:
        """Returns (width, height) from [w, h] or {"width", "height"}."""
        if isinstance(level, dict):
            level = [level.get("width"), level.get("height")]
        if (
            isinstance(level, list)
            and len(level) == 2
            and all(
                isinstance(v, int)
                and not isinstance(v, bool)
                and MIN_LEVEL_SIZE <= v <= MAX_LEVEL_SIZE
                for v in level
            )
        ):
            return (level[0], level[1])
        return None

    @staticmethod
    def _get_levels(data: dict[str, Any]) -> list[tuple[int, int]]:
        """Returns the valid (width, height) levels, or the defaults."""
        if "levels" not in data:
            _warn("Missing key 'levels'. Using default levels.")
            return list(DEFAULT_LEVELS)
        raw = data["levels"]
        if not isinstance(raw, list):
            _warn("'levels' must be a list of levels "
                  "({\"width\": w, \"height\": h} or [w, h]). "
                  "Using default levels.")
            return list(DEFAULT_LEVELS)
        if len(raw) > MAX_LEVELS:
            _warn(f"Too many levels ({len(raw)}). "
                  f"Only the first {MAX_LEVELS} are used.")
            raw = raw[:MAX_LEVELS]

        levels: list[tuple[int, int]] = []
        for index, level in enumerate(raw, start=1):
            size = ConfigLoader._parse_level(level)
            if size is None:
                _warn(f"Invalid level #{index}: {level!r}. Sizes must be "
                      f"between {MIN_LEVEL_SIZE} and {MAX_LEVEL_SIZE}. "
                      "Skipping it.")
            else:
                levels.append(size)

        if not levels:
            _warn("No valid levels found. Using default levels.")
            return list(DEFAULT_LEVELS)
        return levels

    @staticmethod
    def remove_comments(content: str) -> str:
        """Removes comment lines
        (starting with #) from the raw file content."""
        lines = content.splitlines()
        valid_lines = []

        for line in lines:
            stripped = line.strip()
            if not stripped.startswith("#"):
                valid_lines.append(line)
        return "\n".join(valid_lines)

    @staticmethod
    def _read_config(file_path: str) -> Config:
        """Reads and validates the file. Handles the expected errors."""
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                content = file.read(MAX_FILE_SIZE + 1)
        except (OSError, UnicodeDecodeError) as error:
            _warn(f"Cannot read '{file_path}': {error}. "
                  "Using default values.")
            return ConfigLoader._default_config()
        if len(content) > MAX_FILE_SIZE:
            _warn(f"'{file_path}' is too large (over {MAX_FILE_SIZE} "
                  "bytes). Using default values.")
            return ConfigLoader._default_config()

        content = ConfigLoader.remove_comments(content)

        try:
            data = json.loads(content)
        except (ValueError, RecursionError) as error:
            _warn(f"Invalid JSON: {error}. Using default values.")
            return ConfigLoader._default_config()

        if not isinstance(data, dict):
            _warn("The config root must be a JSON object. "
                  "Using default values.")
            return ConfigLoader._default_config()

        get_int = ConfigLoader._get_int
        return Config(
            lives=get_int(
                data, "lives", DEFAULT_LIVES, MIN_LIVES, MAX_LIVES),
            points_per_pacgum=get_int(
                data, "points_per_pacgum", DEFAULT_POINTS_PER_PACGUM,
                MIN_POINTS, MAX_POINTS),
            points_per_super_pacgum=get_int(
                data, "points_per_super_pacgum",
                DEFAULT_POINTS_PER_SUPER_PACGUM, MIN_POINTS, MAX_POINTS),
            points_per_ghost=get_int(
                data, "points_per_ghost", DEFAULT_POINTS_PER_GHOST,
                MIN_POINTS, MAX_POINTS),
            seed=get_int(
                data, "seed", DEFAULT_SEED, MIN_SEED, MAX_SEED),
            level_max_time=get_int(
                data, "level_max_time", DEFAULT_LEVEL_MAX_TIME,
                MIN_LEVEL_TIME, MAX_LEVEL_TIME),
            levels=ConfigLoader._get_levels(data),
            highscore_filename=ConfigLoader._get_str(
                data, "highscore_filename", DEFAULT_HIGHSCORE_FILENAME),
        )

    @staticmethod
    def load_config(file_path: str) -> Config:
        """Loads, parses and validates the config file.

        Args:
            file_path: Path to the JSON config file.

        Returns:
            A valid Config. It never raises: on any problem the affected
            values (or the whole config) fall back to safe defaults.
        """
        try:
            return ConfigLoader._read_config(file_path)
        except Exception as error:
            _warn(f"Unexpected error while loading '{file_path}': "
                  f"{error}. Using default values.")
            return ConfigLoader._default_config()
