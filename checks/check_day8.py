from core.enums import Direction, GhostMode
from core.models.ghost import Ghost
from core.pathfinding import bfs_path, bfs_distances, reachable_tiles
from core.maze_loader import MazeLoader

maze = MazeLoader.generate_maze((20, 10), 42)
center = maze.get_center_position()
corners = maze.get_corners()
DT = 1 / 60


def new_ghost(pos, mode=GhostMode.CHASE, spawn=None):
    return Ghost(pos, Direction.NONE, 'g', maze, spawn or pos, mode, 0)


def tiles_moved(ghost, seconds, target):
    """Counts the tiles walked while the ghost runs for some seconds."""
    moved, last = 0, ghost.current_position
    for _ in range(int(seconds / DT)):
        ghost.update(DT, target)
        if ghost.current_position != last:
            moved += 1
            last = ghost.current_position
    return moved

# 1) frightened timer
g = new_ghost(corners[0])
g.become_frightened()
for _ in range(int(7.9 / DT)):
    g.update(DT, center)
still = g.current_mode
for _ in range(int(0.3 / DT)):
    g.update(DT, center)
print("1) still frightened at 7.9s:", still == GhostMode.FRIGHTENED,
      "| back to CHASE after 8.2s:", g.current_mode == GhostMode.CHASE)

# 2) frightened is slower than chase
a, b = new_ghost(corners[0]), new_ghost(corners[0])
b.become_frightened()
print("2) tiles in 1s  chase:", tiles_moved(a, 1.0, center),
      " frightened:", tiles_moved(b, 1.0, center), "(expect ~7 vs ~4)")

# 3) frightened ghost moves away from the player
g = new_ghost(corners[3])
start = bfs_distances(maze, center)[g.current_position]
g.become_frightened()
for _ in range(int(3 / DT)):
    g.update(DT, center)
end = bfs_distances(maze, center)[g.current_position]
print("3) walking distance to player before/after 3s fleeing:", start, "->", end)

# 4) get_eaten only when edible; eaten ghost is not re-frightened
g = new_ghost(corners[0])
print("4) not edible -> get_eaten:", g.get_eaten(), end=" | ")
g.become_frightened()
print("edible -> get_eaten:", g.get_eaten(), end=" | ")
g.become_frightened()
print("frightened again while EATEN ignored:", g.current_mode == GhostMode.EATEN)

# 5) eaten ghost walks home, waits, then chases again
home = corners[3]
g = new_ghost(corners[0], spawn=home)
g.become_frightened()
g.get_eaten()
dist = len(bfs_path(maze, g.current_position, home))
t, arrived = 0.0, None
while g.current_mode == GhostMode.EATEN and t < 60:
    g.update(DT, center)
    t += DT
    if arrived is None and g.current_position == home:
        arrived = t
expected = dist / (7.0 * Ghost.EATEN_SPEED_FACTOR) + Ghost.HOUSE_DELAY
print(f"5) path {dist} tiles; arrived at {arrived:.2f}s; CHASE again at {t:.2f}s"
      f" (expected ~{expected:.2f}s); mode:", g.current_mode.name)

# 6) never inside a wall, whatever the mode
r_walls = 0
g = new_ghost(corners[1])
for i in range(3000):
    if i % 400 == 0:
        g.become_frightened()
    if i % 400 == 200:
        g.get_eaten()
    g.update(DT, center)
    r_walls += maze.is_wall(g.current_position)
print("6) wall entries over 3000 frames with mode changes:", r_walls)
print("7) all tiles reachable:", reachable_tiles(maze, center) == maze.paths)