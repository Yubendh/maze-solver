from collections import deque
from datetime import datetime
from pathlib import Path
import json
import random

START = 2
END = 3
WALL = 1
OPEN = 0
DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]

DEFAULT_GRID = [
    [2, 0, 0, 0, 1, 0, 0, 0],
    [1, 1, 1, 0, 1, 0, 1, 0],
    [0, 0, 0, 0, 0, 0, 1, 0],
    [0, 1, 1, 1, 1, 0, 1, 0],
    [0, 0, 0, 0, 1, 0, 0, 0],
    [0, 1, 1, 0, 1, 1, 1, 3],
]

GRID = [row[:] for row in DEFAULT_GRID]

DEFAULT_ROWS = 12
DEFAULT_COLS = 18
DEFAULT_WALL_PROBABILITY = 0.32
MAX_GENERATION_ATTEMPTS = 500


def find_value(value):
    for r, row in enumerate(GRID):
        for c, cell in enumerate(row):
            if cell == value:
                return r, c
    raise ValueError("missing start or end")


def inside(r, c):
    return 0 <= r < len(GRID) and 0 <= c < len(GRID[0])


def walkable(r, c):
    if not inside(r, c):
        return False
    return GRID[r][c] != WALL


def dfs():
    start = find_value(START)
    end = find_value(END)
    visited = [[False] * len(GRID[0]) for _ in GRID]
    stack = [(start, iter(DIRECTIONS))]
    visited[start[0]][start[1]] = True
    path = [start]

    if start == end:
        return path

    while stack:
        (r, c), neighbors = stack[-1]
        try:
            dr, dc = next(neighbors)
        except StopIteration:
            stack.pop()
            path.pop()
            continue

        nr, nc = r + dr, c + dc
        if walkable(nr, nc) and not visited[nr][nc]:
            visited[nr][nc] = True
            path.append((nr, nc))
            if (nr, nc) == end:
                return path[:]
            stack.append(((nr, nc), iter(DIRECTIONS)))

    return []


def bfs():
    start = find_value(START)
    end = find_value(END)
    queue = deque([start])
    visited = [[False] * len(GRID[0]) for _ in GRID]
    visited[start[0]][start[1]] = True
    parents = [[None] * len(GRID[0]) for _ in GRID]
    seen = 0

    while queue:
        r, c = queue.popleft()
        seen += 1
        if (r, c) == end:
            return rebuild(parents, end), seen
        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if walkable(nr, nc) and not visited[nr][nc]:
                visited[nr][nc] = True
                parents[nr][nc] = (r, c)
                queue.append((nr, nc))
    return [], seen


def rebuild(parents, end):
    path = []
    node = end
    while node:
        path.append(node)
        node = parents[node[0]][node[1]]
    path.reverse()
    return path


def render(path):
    marks = {node: True for node in path}
    lines = []
    for r, row in enumerate(GRID):
        chars = []
        for c, cell in enumerate(row):
            if cell == START:
                chars.append('S')
            elif cell == END:
                chars.append('E')
            elif cell == WALL:
                chars.append('#')
            elif (r, c) in marks:
                chars.append('*')
            else:
                chars.append('.')
        lines.append(''.join(chars))
    return '\n'.join(lines)


def export_json(dfs_path, bfs_path, bfs_seen):
    generated_at = datetime.utcnow().isoformat() + "Z"
    data = {
        "grid": GRID,
        "dfsPath": [dict(row=r, col=c) for r, c in dfs_path],
        "bfsResult": {
            "path": [dict(row=r, col=c) for r, c in bfs_path],
            "visitedCells": bfs_seen,
            "pathLength": len(bfs_path),
        },
        "generatedAt": generated_at,
    }
    Path("web").mkdir(exist_ok=True)
    Path("web/maze-data.json").write_text(json.dumps(data, indent=2))
    return generated_at


def _build_candidate_grid(rows, cols, wall_probability, start_pos=(0, 0), end_pos=None):
    if end_pos is None:
        end_pos = (rows - 1, cols - 1)
    
    grid = []
    for r in range(rows):
        row = []
        for c in range(cols):
            if (r, c) == start_pos:
                row.append(START)
            elif (r, c) == end_pos:
                row.append(END)
            else:
                row.append(WALL if random.random() < wall_probability else OPEN)
        grid.append(row)
    return grid


def generate_random_grid(
    rows=DEFAULT_ROWS,
    cols=DEFAULT_COLS,
    wall_probability=DEFAULT_WALL_PROBABILITY,
    max_attempts=MAX_GENERATION_ATTEMPTS,
    start_pos=(0, 0),
    end_pos=None,
):
    global GRID
    if rows < 2 or cols < 2:
        raise ValueError("maze must be at least 2x2 to place start and end")
    
    if end_pos is None:
        end_pos = (rows - 1, cols - 1)

    snapshot = GRID
    for attempt in range(1, max_attempts + 1):
        candidate = _build_candidate_grid(rows, cols, wall_probability, start_pos, end_pos)
        GRID = candidate
        try:
            path, _ = bfs()
        finally:
            GRID = snapshot
        if path:
            return candidate
    raise RuntimeError(
        f"could not build a solvable maze after {max_attempts} attempts; try reducing the wall probability"
    )


def solve_maze(
    rows=DEFAULT_ROWS,
    cols=DEFAULT_COLS,
    wall_probability=DEFAULT_WALL_PROBABILITY,
    start_pos=(0, 0),
    end_pos=None,
):
    global GRID
    GRID = generate_random_grid(rows, cols, wall_probability, start_pos=start_pos, end_pos=end_pos)
    dfs_path = dfs()
    bfs_path, visited = bfs()
    return dfs_path, bfs_path, visited


def run_and_export():
    dfs_path, bfs_path, visited = solve_maze()
    generated_at = export_json(dfs_path, bfs_path, visited)
    return dfs_path, bfs_path, visited, generated_at


def main():
    print("DFS is the primary solver. BFS is here for comparison.\n")
    dfs_path, bfs_path, visited, generated_at = run_and_export()
    print("DFS path length:", len(dfs_path))
    print(render(dfs_path))
    print()

    print("BFS path length:", len(bfs_path))
    print("BFS visited cells:", visited)
    print(render(bfs_path))
    print()

    rows, cols = len(GRID), len(GRID[0])
    print(
        f"Generated a random {rows}x{cols} maze and wrote web/maze-data.json at {generated_at}. "
        "Refresh the web viewer to see updates."
    )


if __name__ == "__main__":
    main()
