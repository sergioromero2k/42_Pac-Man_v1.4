import random

from core.config import Config
from core.enums import Direction
from core.game_state import GameState, LevelResult
from core.maze_loader import MazeLoaderError

config = Config(lives=3, points_per_pacgum=10, points_per_super_pacgum=50,
                points_per_ghost=200, seed=42, level_max_time=90,
                levels=[(20, 10), (22, 12)], highscore_filename="x.json")
TICK = 0.001   # tiny dt: runs the rules without moving anyone


def fresh():
    return GameState(config, 1)


def first(state, is_super):
    return next(p for p in state.pacgums if p.is_super == is_super)


# 1) construction
s = fresh()
normal = sum(not p.is_super for p in s.pacgums)
supers = sum(p.is_super for p in s.pacgums)
print("1) pacgums normal/super:", normal, supers, "| ghosts:",
      len(s.ghosts), "distinct spawns:",
      len({g.spawn_position for g in s.ghosts}),
      "| player at center:",
      s.player.current_position == s.maze.get_center_position())

# 2) normal pacgum: +10, only once
s = fresh()
g = first(s, False)
s.player.current_position = g.pos
s.update(TICK)
s.update(TICK)
print("2) score after eating twice on the same tile:",
      s.player.total_score, "(expect 10)")

# The only tile without a pacgum is the center, so ghost/player meetings
# are staged there; the corners hold super-pacgums (and the ghosts' homes).


def meet_at_center(state, ghost):
    """Puts the ghost and the player together on the pacgum-free tile."""
    center = state.maze.get_center_position()
    ghost.current_position = center
    state.player.current_position = center


# 3) super pacgum: +50 and all ghosts frightened
s = fresh()
center = s.maze.get_center_position()
for gh in s.ghosts:
    gh.current_position = center          # away from the corner
s.player.current_position = first(s, True).pos
s.update(TICK)
print("3) score:", s.player.total_score, "| ghost modes:",
      sorted({gh.current_mode.name for gh in s.ghosts}))

# 4) eating a frightened ghost: +200 and it becomes EATEN
s = fresh()
ghost = s.ghosts[0]
ghost.become_frightened()
meet_at_center(s, ghost)
s.update(TICK)
print("4) score:", s.player.total_score, "| ghost:", ghost.current_mode.name,
      "| lives:", s.player.remaining_lives)

# 5) touching a normal ghost: lose a life, everybody goes back home
s = fresh()
meet_at_center(s, s.ghosts[1])
s.update(TICK)
print("5) lives:", s.player.remaining_lives, "| result:", s.result.name,
      "| player back at center:",
      s.player.current_position == s.maze.get_center_position(),
      "| ghosts at spawn:",
      all(gh.current_position == gh.spawn_position for gh in s.ghosts))

# 6) last life -> GAME_OVER; harmless eyes do not kill
s = fresh()
s.player.remaining_lives = 1
meet_at_center(s, s.ghosts[2])
s.update(TICK)
print("6) result after losing the last life:", s.result.name, end=" | ")
s = fresh()
ghost = s.ghosts[2]
ghost.become_frightened()
ghost.get_eaten()
meet_at_center(s, ghost)
s.update(TICK)
print("touching EATEN ghost -> lives:", s.player.remaining_lives)

# 7) eating everything clears the level
s = fresh()
for p in list(s.pacgums):
    s.player.current_position = p.pos
    s.update(TICK)
    if s.is_over():
        break
print("7) result:", s.result.name, "| left:", s.get_remaining_pacgums(),
      "| score:", s.player.total_score)

# 8) time limit
s = fresh()
frames = 0
while not s.is_over() and frames < 100000:
    s.update(1 / 60)
    frames += 1
    if s.result == LevelResult.GAME_OVER:
        s.result = LevelResult.PLAYING   # ignore deaths in this check
        s.player.remaining_lives = 3
print("8) result:", s.result.name, "| time_left:", s.time_left)

# 9) next level keeps the player (score and lives)
s1 = fresh()
s1.player.total_score, s1.player.remaining_lives = 1234, 2
s2 = GameState(config, 2, s1.player)
print("9) level 2 keeps player:", s2.player is s1.player,
      s2.player.total_score, s2.player.remaining_lives,
      "| new maze:", s2.maze is not s1.maze,
      "| player on path:", s2.maze.is_path(s2.player.current_position))

# 10) errors the engine must handle
for bad in (0, 3):
    try:
        GameState(config, bad)
    except ValueError as e:
        print("10) level", bad, "-> ValueError:", e)
bad_config = Config(3, 10, 50, 200, 42, 90, [(0, 0)], "x.json")
try:
    GameState(bad_config, 1)
except MazeLoaderError as e:
    print("10) generator failure -> MazeLoaderError:", e)

# 11) long random game: no exceptions, nobody inside a wall
rng = random.Random(7)
walls = events = 0
for game in range(20):
    s = GameState(config, 1)
    s.player.remaining_lives = 99
    for frame in range(60 * 60):
        if frame % 15 == 0:
            s.handle_input(rng.choice(
                [Direction.UP, Direction.DOWN, Direction.LEFT,
                 Direction.RIGHT]))
        s.update(1 / 60)
        walls += s.maze.is_wall(s.player.current_position)
        walls += sum(s.maze.is_wall(g.current_position) for g in s.ghosts)
        if s.is_over():
            events += 1
            break
print("11) 20 random games: wall entries:", walls, "| games ended early:",
      events)