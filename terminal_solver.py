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
import cell_parser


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


def _prompt_cell(prompt: str, rows: int, cols: int, default_input: str = "") -> tuple[int, int]:
    """Prompt user for a cell position and parse it.
    
    Args:
        prompt: Prompt message to display
        rows: Number of rows in the maze
        cols: Number of columns in the maze
        default_input: Default value if user presses Enter
    
    Returns:
        Tuple of (row, col) position
    """
    print(f"\n{prompt}")
    print("  Examples: TL, BR, MM, 0,0, 2,5, 'Top Left', 'Bottom Right'")
    
    while True:
        user_input = input(f"Enter cell [{default_input}]: ").strip()
        if not user_input and default_input:
            user_input = default_input
        
        try:
            position = cell_parser.parse_cell_input(user_input, rows, cols)
            position_name = cell_parser.get_position_name(position[0], position[1], rows, cols)
            print(f"  → Using {position_name} at position {position}")
            return position
        except ValueError as e:
            print(f"  Error: {e}")
            print("  Please try again.")


def _prompt_parameters() -> tuple[int, int, float, tuple[int, int], tuple[int, int]]:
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
    
    # Prompt for start and end cells
    while True:
        start_pos = _prompt_cell("Select start cell:", rows, cols, "TL")
        end_pos = _prompt_cell("Select end cell:", rows, cols, "BR")
        
        try:
            cell_parser.validate_start_end(start_pos, end_pos)
            break
        except ValueError as e:
            print(f"\n  Error: {e}")
            print("  Please select different start and end positions.\n")
    
    return rows, cols, wall_probability, start_pos, end_pos


def main() -> None:
    print("\n=== Maze Solver CLI ===")
    rows, cols, wall_probability, start_pos, end_pos = _prompt_parameters()
    print("")

    try:
        dfs_path, bfs_path, bfs_seen = solver.solve_maze(
            rows=rows,
            cols=cols,
            wall_probability=wall_probability,
            start_pos=start_pos,
            end_pos=end_pos,
        )
    except RuntimeError as exc:
        print(f"Could not generate a solvable maze: {exc}")
        sys.exit(1)

    start_name = cell_parser.get_position_name(start_pos[0], start_pos[1], rows, cols)
    end_name = cell_parser.get_position_name(end_pos[0], end_pos[1], rows, cols)
    
    print(f"Generated {rows}x{cols} maze (wall probability {wall_probability:.2f}).")
    print(f"Start: {start_name} | End: {end_name}\n")

    print("DFS result:")
    print(f"  Path length: {len(dfs_path)}")
    print("")

    print("BFS result:")
    print(f"  Path length: {len(bfs_path)}")
    print(f"  Visited cells: {bfs_seen}")


if __name__ == "__main__":
    main()
