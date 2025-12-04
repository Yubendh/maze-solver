"""Test script for cell_parser module."""

import cell_parser

def test_short_codes():
    """Test short code parsing."""
    print("Testing Short Codes:")
    print("=" * 50)
    
    rows, cols = 6, 8
    test_cases = ["TL", "TM", "TR", "ML", "MM", "MR", "BL", "BM", "BR"]
    
    for code in test_cases:
        try:
            pos = cell_parser.parse_cell_input(code, rows, cols)
            name = cell_parser.get_position_name(pos[0], pos[1], rows, cols)
            print(f"  {code:3s} → {pos} = {name}")
        except ValueError as e:
            print(f"  {code:3s} → ERROR: {e}")
    print()

def test_coordinates():
    """Test coordinate parsing."""
    print("Testing Coordinates:")
    print("=" * 50)
    
    rows, cols = 6, 8
    test_cases = ["0,0", "2,3", "5,7", "3,4", "0,7"]
    
    for coord in test_cases:
        try:
            pos = cell_parser.parse_cell_input(coord, rows, cols)
            name = cell_parser.get_position_name(pos[0], pos[1], rows, cols)
            print(f"  {coord:6s} → {pos} = {name}")
        except ValueError as e:
            print(f"  {coord:6s} → ERROR: {e}")
    print()

def test_full_names():
    """Test full name parsing."""
    print("Testing Full Names:")
    print("=" * 50)
    
    rows, cols = 6, 8
    test_cases = [
        "Top Left",
        "top middle",  # Case insensitive
        "Middle Right",
        "BOTTOM LEFT",  # Case insensitive
    ]
    
    for name in test_cases:
        try:
            pos = cell_parser.parse_cell_input(name, rows, cols)
            canonical_name = cell_parser.get_position_name(pos[0], pos[1], rows, cols)
            print(f"  '{name}' → {pos} = {canonical_name}")
        except ValueError as e:
            print(f"  '{name}' → ERROR: {e}")
    print()

def test_edge_cases():
    """Test edge cases and error handling."""
    print("Testing Edge Cases:")
    print("=" * 50)
    
    rows, cols = 6, 8
    
    # Invalid inputs
    invalid_cases = [
        "XY",           # Invalid short code
        "10,10",        # Out of bounds
        "-1,0",         # Negative coordinate
        "0",            # Missing comma
        "a,b",          # Non-numeric
        "Invalid Name", # Unknown name
    ]
    
    for test_input in invalid_cases:
        try:
            pos = cell_parser.parse_cell_input(test_input, rows, cols)
            print(f"  '{test_input}' → {pos} (UNEXPECTED SUCCESS)")
        except ValueError as e:
            print(f"  '{test_input}' → ERROR (expected): {e}")
    
    print()
    
    # Test start/end validation
    print("Testing Start/End Validation:")
    print("-" * 50)
    
    try:
        cell_parser.validate_start_end((0, 0), (0, 0))
        print("  Same position → UNEXPECTED SUCCESS")
    except ValueError as e:
        print(f"  Same position → ERROR (expected): {e}")
    
    try:
        cell_parser.validate_start_end((0, 0), (5, 7))
        print("  Different positions → SUCCESS")
    except ValueError as e:
        print(f"  Different positions → ERROR: {e}")
    
    print()

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("Cell Parser Test Suite")
    print("=" * 50 + "\n")
    
    test_short_codes()
    test_coordinates()
    test_full_names()
    test_edge_cases()
    
    print("=" * 50)
    print("All tests completed!")
    print("=" * 50 + "\n")
