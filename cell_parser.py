"""Cell position parser for maze solver.

Supports three input formats:
1. Short codes: TL, TM, TR, ML, MM, MR, BL, BM, BR
2. Coordinates: "0,0", "2,1", etc.
3. Full names: "Top Left", "Middle Middle", etc.
"""

from __future__ import annotations
from typing import Tuple

# Short code to full name mapping
SHORT_CODE_MAP = {
    "TL": "Top Left",
    "TM": "Top Middle",
    "TR": "Top Right",
    "ML": "Middle Left",
    "MM": "Middle Middle",
    "MR": "Middle Right",
    "BL": "Bottom Left",
    "BM": "Bottom Middle",
    "BR": "Bottom Right",
}

# Full name to position calculator mapping (positions are relative to rows/cols)
POSITION_MAP = {
    "Top Left": lambda rows, cols: (0, 0),
    "Top Middle": lambda rows, cols: (0, cols // 2),
    "Top Right": lambda rows, cols: (0, cols - 1),
    "Middle Left": lambda rows, cols: (rows // 2, 0),
    "Middle Middle": lambda rows, cols: (rows // 2, cols // 2),
    "Middle Right": lambda rows, cols: (rows // 2, cols - 1),
    "Bottom Left": lambda rows, cols: (rows - 1, 0),
    "Bottom Middle": lambda rows, cols: (rows - 1, cols // 2),
    "Bottom Right": lambda rows, cols: (rows - 1, cols - 1),
}


def parse_cell_input(user_input: str, rows: int, cols: int) -> Tuple[int, int]:
    """Parse user input and return (row, col) position.
    
    Args:
        user_input: User input string (short code, coordinates, or full name)
        rows: Number of rows in the maze
        cols: Number of columns in the maze
    
    Returns:
        Tuple of (row, col) position
    
    Raises:
        ValueError: If input is invalid or position is out of bounds
    """
    user_input = user_input.strip()
    
    # Try short code first (case insensitive)
    short_code = user_input.upper()
    if short_code in SHORT_CODE_MAP:
        full_name = SHORT_CODE_MAP[short_code]
        return POSITION_MAP[full_name](rows, cols)
    
    # Try full name (case insensitive)
    for full_name, position_func in POSITION_MAP.items():
        if user_input.lower() == full_name.lower():
            return position_func(rows, cols)
    
    # Try coordinate format "row,col"
    if "," in user_input:
        try:
            parts = user_input.split(",")
            if len(parts) != 2:
                raise ValueError("Coordinates must be in format 'row,col'")
            
            row = int(parts[0].strip())
            col = int(parts[1].strip())
            
            # Validate bounds
            if not (0 <= row < rows):
                raise ValueError(f"Row {row} is out of bounds (must be 0-{rows-1})")
            if not (0 <= col < cols):
                raise ValueError(f"Column {col} is out of bounds (must be 0-{cols-1})")
            
            return (row, col)
        except ValueError as e:
            if "invalid literal" in str(e):
                raise ValueError("Coordinates must be valid integers") from e
            raise
    
    # If none of the formats matched
    raise ValueError(
        f"Invalid input '{user_input}'. Use short codes (TL, BR, etc.), "
        f"coordinates (0,0), or full names (Top Left, etc.)"
    )


def validate_start_end(start: Tuple[int, int], end: Tuple[int, int]) -> None:
    """Validate that start and end positions are different.
    
    Args:
        start: Starting position (row, col)
        end: Ending position (row, col)
    
    Raises:
        ValueError: If start and end are the same position
    """
    if start == end:
        raise ValueError("Start and end positions must be different")


def get_position_name(row: int, col: int, rows: int, cols: int) -> str:
    """Get the human-readable name for a position if it matches a named position.
    
    Args:
        row: Row position
        col: Column position
        rows: Total rows in maze
        cols: Total columns in maze
    
    Returns:
        Human-readable name or coordinate string
    """
    for name, position_func in POSITION_MAP.items():
        if position_func(rows, cols) == (row, col):
            return name
    return f"({row},{col})"
