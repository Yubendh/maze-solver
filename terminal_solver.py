"""Terminal interface for the maze solver.

This script reuses the existing maze_solver module to generate a random maze
and print DFS/BFS results in the terminal. It lets the user specify maze size
(and optionally wall probability) interactively so there is no need to modify
maze_solver.py's web-focused entry point.
"""

from __future__ import annotations

import sys
from typing import Callable

import maze_solver as solver


def _read_number(
    prompt: str,
    default_value: float,
    cast: Callable[[str], float],
    validate: Callable[[float], bool],
    error_message: str,
) -> float:
    """Read and validate numeric user input, falling back to default."""
    while True:
        raw_value = input(f"{prompt} [{default_value}]: ").strip()
        if not raw_value:
            return default_value
        try:
            numeric_value = cast(raw_value)
        except ValueError:
            print("Please enter a valid number.")
            continue
        if validate(numeric_value):
            return numeric_value
        print(error_message)


def _prompt_parameters() -> tuple[int, int, float]:
    rows = int(
        _read_number(
            prompt="How many rows should the maze have?",
            default_value=solver.DEFAULT_ROWS,
            cast=int,
            validate=lambda value: value >= 2,
            error_message="Maze rows must be at least 2 to fit start and end.",
        )
    )
    cols = int(
        _read_number(
            prompt="How many columns should the maze have?",
            default_value=solver.DEFAULT_COLS,
            cast=int,
            validate=lambda value: value >= 2,
            error_message="Maze columns must be at least 2 to fit start and end.",
        )
    )
    wall_probability = _read_number(
        prompt="Wall probability (0.0 - 0.9)",
        default_value=solver.DEFAULT_WALL_PROBABILITY,
        cast=float,
        validate=lambda value: 0.0 <= value <= 0.9,
        error_message="Wall probability must be between 0.0 and 0.9.",
    )
    return rows, cols, wall_probability


def main() -> None:
    print("\n=== Maze Solver CLI ===")
    rows, cols, wall_probability = _prompt_parameters()
    print("")

    try:
        dfs_path, bfs_path, bfs_seen = solver.solve_maze(
            rows=rows,
            cols=cols,
            wall_probability=wall_probability,
        )
    except RuntimeError as exc:
        print(f"Could not generate a solvable maze: {exc}")
        sys.exit(1)

    print(f"Generated {rows}x{cols} maze (wall probability {wall_probability:.2f}).\n")

    print("DFS result:")
    print(f"  Path length: {len(dfs_path)}")
    print("")

    print("BFS result:")
    print(f"  Path length: {len(bfs_path)}")
    print(f"  Visited cells: {bfs_seen}")


if __name__ == "__main__":
    main()
