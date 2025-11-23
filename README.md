# Capital Gains Tax Calculator

A Python-based command-line tool that calculates capital gains taxes on stock trading operations according to Brazilian tax rules.

## Overview

This application processes stock trading operations (buy/sell) and calculates the applicable capital gains tax for each transaction. It implements the following tax rules:

- **Tax Rate**: 20% on profits from sell operations
- **Tax Exemption**: Sales with total value ≤ R$ 20,000 are exempt from taxation
- **Loss Deduction**: Accumulated losses from previous operations are deducted from future profits before tax calculation
- **No Tax on Purchases**: Buy operations never generate tax

## Requirements

- Python 3.6 or higher
- pytest (for running tests)

## Installation

No additional dependencies are required for running the main script. For testing, install pytest:

```bash
pip install pytest
```

Or create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install pytest
```

## How to Run

The script reads JSON-formatted trading operations from standard input and outputs the calculated taxes for each operation.

### Basic Usage

```bash
python3 main.py < input.txt
```

### Interactive Input

You can also pipe operations directly:

```bash
echo '[{"operation":"buy", "unit-cost":10.00, "quantity": 100}]' | python3 main.py
```

### Input Format

Each line of input should be a JSON array containing operation objects. Each operation has three fields:

- `operation`: Either "buy" or "sell"
- `unit-cost`: The price per share (float)
- `quantity`: The number of shares (integer)

Example:
```json
[{"operation":"buy", "unit-cost":10.00, "quantity": 100}, {"operation":"sell", "unit-cost":15.00, "quantity": 50}]
```

### Output Format

The script outputs one JSON array per input line, where each element contains the tax for the corresponding operation:

```json
[{"tax": 0.0}, {"tax": 0.0}]
```

## Running Tests

The project includes both unit tests and integration tests.

### Run All Tests

```bash
pytest
```

### Run Specific Test Suites

Unit tests only:
```bash
pytest tests/test_unit.py
```

Integration tests only:
```bash
pytest tests/test_integration.py
```

### Verbose Output

```bash
pytest -v
```

## Functional Architecture

### Core Components

#### 1. **PortfolioState** (Data Model)
A frozen dataclass that represents the current state of the stock portfolio:
- `quantity`: Current number of shares held
- `weighted_avg_price`: Weighted average purchase price per share
- `accumulated_loss`: Total losses carried forward from previous operations

#### 2. **Operation Handlers**

**`handle_buy(state, quantity, unit_cost)`**
- Updates the portfolio quantity
- Recalculates weighted average price using the formula: `(old_qty × old_price + new_qty × new_price) / total_qty`
- Preserves accumulated losses
- Returns new state and tax (always 0.0 for purchases)

**`handle_sell(state, quantity, unit_cost)`**
- Calculates profit/loss: `(sell_price - weighted_avg_price) × quantity`
- For **profits**: 
  - Deducts accumulated losses first
  - Applies 20% tax only if total operation value > R$ 20,000
- For **losses**: Adds to accumulated loss counter
- Updates portfolio quantity
- Returns new state and calculated tax

#### 3. **Processing Pipeline**

**`process_operation(state, operation)`**
- Routes each operation to the appropriate handler (buy/sell)
- Returns updated state and tax amount

**`calculate_taxes(operations)`**
- Main business logic function
- Maintains portfolio state across multiple operations
- Processes operations sequentially
- Returns list of tax results, one per operation

**`main()`**
- CLI entry point
- Reads JSON from stdin line by line
- Processes each line as an independent sequence of operations
- Outputs results to stdout

### Data Flow

```
Input (stdin) → JSON Parse → calculate_taxes() → Process Operations
                                      ↓
                              PortfolioState (maintained)
                                      ↓
                         handle_buy() / handle_sell()
                                      ↓
                          Calculate Tax & Update State
                                      ↓
                           Output (stdout) ← JSON Format
```

### Key Design Principles

1. **Immutability**: `PortfolioState` uses frozen dataclass to prevent accidental state mutations
2. **Pure Functions**: Operation handlers are side-effect-free, returning new state rather than modifying existing
3. **Separation of Concerns**: I/O, business logic, and calculations are cleanly separated
4. **Type Safety**: Type hints throughout for better IDE support and documentation
5. **Stateless Processing**: Each input line is processed independently with its own state

### Tax Calculation Logic

The tax calculation follows this sequence for sell operations:

1. Calculate gross profit: `(unit_cost - weighted_avg_price) × quantity`
2. If profit > 0:
   - Subtract accumulated losses
   - Apply exemption rule (total value ≤ R$ 20,000)
   - Calculate 20% tax on remaining profit
3. If loss:
   - Add loss to accumulated_loss
   - Tax = 0

### Testing Strategy

- **Unit Tests**: Test individual functions (`handle_buy`, `handle_sell`, `calculate_taxes`) with various scenarios
- **Integration Tests**: Test the complete CLI workflow using subprocess calls with real input/output
- **Parametrized Tests**: Cover multiple edge cases efficiently using pytest parametrization

## Example

Input:
```bash
echo '[{"operation":"buy", "unit-cost":10.00, "quantity": 10000}, {"operation":"sell", "unit-cost":20.00, "quantity": 5000}, {"operation":"sell", "unit-cost":5.00, "quantity": 5000}]' | python3 main.py
```

Output:
```json
[{"tax": 0.0}, {"tax": 10000.0}, {"tax": 0.0}]
```

Explanation:
1. Buy 10,000 shares at R$ 10.00 → no tax
2. Sell 5,000 shares at R$ 20.00 → profit of R$ 50,000 → tax = R$ 10,000
3. Sell 5,000 shares at R$ 5.00 → loss of R$ 25,000 → accumulated for future deduction

## License

This project is licensed under the MIT License.