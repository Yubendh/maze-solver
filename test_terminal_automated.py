"""Automated test for terminal solver with various input formats."""

import sys
import io
from contextlib import redirect_stdout

# Simulate user inputs for different test cases
test_cases = [
    {
        "name": "Short codes (TL to BR)",
        "inputs": ["12", "18", "0.32", "TL", "BR"],
        "description": "Using default settings with short codes"
    },
    {
        "name": "Coordinates (0,0 to 5,9)",
        "inputs": ["6", "10", "0.3", "0,0", "5,9"],
        "description": "Using coordinates"
    },
    {
        "name": "Full names",
        "inputs": ["8", "12", "0.25", "Top Left", "Bottom Right"],
        "description": "Using full position names"
    },
    {
        "name": "Mixed: MM to BR",
        "inputs": ["10", "15", "0.3", "MM", "BR"],
        "description": "Start at middle, end at bottom right"
    },
]

def simulate_terminal_solver(inputs):
    """Simulate running terminal_solver with predefined inputs."""
    import terminal_solver
    
    # Create a StringIO object to simulate user input
    input_stream = io.StringIO("\n".join(inputs) + "\n")
    output_stream = io.StringIO()
    
    # Replace sys.stdin temporarily
    original_stdin = sys.stdin
    sys.stdin = input_stream
    
    try:
        with redirect_stdout(output_stream):
            terminal_solver.main()
        return output_stream.getvalue()
    except Exception as e:
        return f"ERROR: {e}"
    finally:
        sys.stdin = original_stdin

if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("Automated Terminal Solver Tests")
    print("=" * 70 + "\n")
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"Test {i}: {test_case['name']}")
        print(f"Description: {test_case['description']}")
        print(f"Inputs: {test_case['inputs']}")
        print("-" * 70)
        
        output = simulate_terminal_solver(test_case['inputs'])
        
        # Check for success indicators
        if "Generated" in output and "DFS result:" in output and "BFS result:" in output:
            print("✓ Test PASSED")
            # Print summary from output
            lines = output.split('\n')
            for line in lines:
                if "Generated" in line or "Start:" in line or "DFS path" in line or "BFS path" in line or "Visited cells" in line:
                    print(f"  {line.strip()}")
        else:
            print("✗ Test FAILED")
            print(f"Output:\n{output}")
        
        print("\n")
    
    print("=" * 70)
    print("All automated tests completed!")
    print("=" * 70 + "\n")
