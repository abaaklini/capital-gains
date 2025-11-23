import subprocess
import json
import pytest
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT_PATH = os.path.join(PROJECT_ROOT, 'main.py')

@pytest.mark.parametrize("input_data, expected_output", [
    (
        # Case 1
        [{"operation": "buy", "unit-cost": 5000.00, "quantity": 10}, 
         {"operation": "sell", "unit-cost": 4000.00, "quantity": 5}, 
         {"operation": "buy", "unit-cost": 15000.00, "quantity": 5}, 
         {"operation": "buy", "unit-cost": 4000.00, "quantity": 2}, 
         {"operation": "buy", "unit-cost": 23000.00, "quantity": 2}, 
         {"operation": "sell", "unit-cost": 20000.00, "quantity": 1}, 
         {"operation": "sell", "unit-cost": 12000.00, "quantity": 10}, 
         {"operation": "sell", "unit-cost": 15000.00, "quantity": 3}],
        [{"tax": 0.0}, {"tax": 0.0}, {"tax": 0.0}, {"tax": 0.0}, {"tax": 0.0}, {"tax": 0.0}, {"tax": 2000.0}, {"tax": 2400.0}]
    ),
    (
        # Case 2
        [{"operation":"buy", "unit-cost":10.00, "quantity": 10000}, 
         {"operation":"sell", "unit-cost":50.00, "quantity": 10000}, 
         {"operation":"buy", "unit-cost":20.00, "quantity": 10000}, 
         {"operation":"sell", "unit-cost":50.00, "quantity": 10000}],
        [{"tax": 0.0}, {"tax": 80000.0}, {"tax": 0.0}, {"tax": 60000.0}]
    ),
    (
        # Case 3
        [{"operation":"buy", "unit-cost":10.00, "quantity": 100},
         {"operation":"sell", "unit-cost":15.00, "quantity": 50},
         {"operation":"sell", "unit-cost":15.00, "quantity": 50}],
         [{"tax": 0.0},{"tax": 0.0},{"tax": 0.0}]
    ), 
    (
        # Case 4
        [{"operation":"buy", "unit-cost":10.00, "quantity": 10000},
         {"operation":"sell", "unit-cost":20.00, "quantity": 5000},
         {"operation":"sell", "unit-cost":5.00, "quantity": 5000}],
         [{"tax": 0.0},{"tax": 10000.0},{"tax": 0.0}]
    ),
    (
        # Case 5
        [{"operation":"buy", "unit-cost":10.00, "quantity": 100},
         {"operation":"sell", "unit-cost":15.00, "quantity": 50},
         {"operation":"sell", "unit-cost":15.00, "quantity": 50}],
        [{"tax": 0.0},{"tax": 0.0},{"tax": 0.0}]
    ),
    (
        # Case 6
        [{"operation":"buy", "unit-cost":10.00, "quantity": 10000},
         {"operation":"sell", "unit-cost":5.00, "quantity": 5000},
         {"operation":"sell", "unit-cost":20.00, "quantity": 3000}],
        [{"tax": 0.0},{"tax": 0.0},{"tax": 1000.0}]
    ),
    (
        # Case 7
        [{"operation":"buy", "unit-cost":10.00, "quantity": 10000},
         {"operation":"buy", "unit-cost":25.00, "quantity": 5000},
         {"operation":"sell", "unit-cost":15.00, "quantity": 10000}],
        [{"tax": 0.0},{"tax": 0.0},{"tax": 0.0}]
    ),
    (
        # Case 8
        [{"operation":"buy", "unit-cost":10.00, "quantity": 10000},
         {"operation":"sell", "unit-cost":2.00, "quantity": 5000},
         {"operation":"sell", "unit-cost":20.00, "quantity": 2000},
         {"operation":"sell", "unit-cost":20.00, "quantity": 2000},
         {"operation":"sell", "unit-cost":25.00, "quantity": 1000}],
        [{"tax": 0.0},{"tax": 0.0},{"tax": 0.0},{"tax": 0.0},{"tax": 3000.0}]
    ),
    (
        # Case 9
        [{"operation":"buy", "unit-cost":10.00, "quantity": 10000},
         {"operation":"sell", "unit-cost":2.00, "quantity": 5000},
         {"operation":"sell", "unit-cost":20.00, "quantity": 2000},
         {"operation":"sell", "unit-cost":20.00, "quantity": 2000},
         {"operation":"sell", "unit-cost":25.00, "quantity": 1000},
         {"operation":"buy", "unit-cost":20.00, "quantity": 10000},
         {"operation":"sell", "unit-cost":15.00, "quantity": 5000},
         {"operation":"sell", "unit-cost":30.00, "quantity": 4350},
         {"operation":"sell", "unit-cost":30.00, "quantity": 650}],
        [{"tax": 0.0},{"tax": 0.0},{"tax": 0.0},{"tax": 0.0},{"tax": 3000.0}, {"tax": 0.0},{"tax": 0.0},{"tax": 3700.0},{"tax": 0.0}]
    )
])
def test_cli_integration(input_data, expected_output):
    """
    Runs the main.py script as a subprocess, feeding it input_data via stdin,
    and verifying the stdout matches expected_output.
    """
    
    input_str = json.dumps(input_data) + "\n"
    
    process = subprocess.run(
        [sys.executable, SCRIPT_PATH],
        input=input_str,
        capture_output=True,
        text=True,
        check=True
    )
    
    output_lines = process.stdout.strip().split('\n')
    assert len(output_lines) == 1, "Expected exactly one line of output for one line of input"
    
    actual_output = json.loads(output_lines[0])
    
    assert actual_output == expected_output

def test_file_input_integration():
    """
    Tests the script against the existing input.txt file in the repository
    to ensure it handles multi-line file input correctly.
    """
    input_file_path = os.path.join(PROJECT_ROOT, 'input.txt')
    
    if not os.path.exists(input_file_path):
        pytest.skip("input.txt not found")

    with open(input_file_path, 'r') as f:
        input_content = f.read()

    process = subprocess.run(
        [sys.executable, SCRIPT_PATH],
        input=input_content,
        capture_output=True,
        text=True,
        check=True
    )

    output_lines = process.stdout.strip().split('\n')
    
    assert len(output_lines) == 9
    
    first_result = json.loads(output_lines[0])
    assert isinstance(first_result, list)
    assert "tax" in first_result[0]
