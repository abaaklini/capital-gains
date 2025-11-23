#!/usr/bin/env python3

import sys
import json
from dataclasses import dataclass
from typing import List, Dict, Tuple, Any

# We use frozen=True to ensure this state cannot be modified in place.
@dataclass(frozen=True)
class PortfolioState:
    quantity: int = 0
    weighted_avg_price: float = 0.0
    accumulated_loss: float = 0.0

# Input: Current State, Operation Details
# Output: New State, Tax (always 0.0 for buys)
def handle_buy(state: PortfolioState, quantity: int, unit_cost: float) -> Tuple[PortfolioState, float]:
    new_quantity = state.quantity + quantity
    
    # Avoid division by zero
    if new_quantity == 0:
        return PortfolioState(0, 0.0, state.accumulated_loss), 0.0

    total_value = (state.quantity * state.weighted_avg_price) + (quantity * unit_cost)
    new_wap = total_value / new_quantity

    # Return new state with updated WAP and Qty, preserving existing loss
    return PortfolioState(
        quantity=new_quantity,
        weighted_avg_price=new_wap,
        accumulated_loss=state.accumulated_loss
    ), 0.0

# Input: Current State, Operation Details
# Output: New State, Calculated Tax
def handle_sell(state: PortfolioState, quantity: int, unit_cost: float) -> Tuple[PortfolioState, float]:
    total_operation_value = quantity * unit_cost
    diff_per_share = unit_cost - state.weighted_avg_price
    total_profit = diff_per_share * quantity

    tax = 0.0
    new_loss = state.accumulated_loss

    if total_profit > 0:
        # Profit scenario: Deduct accumulated losses first
        if new_loss > 0:
            if new_loss >= total_profit:
                new_loss -= total_profit
                total_profit = 0
            else:
                total_profit -= new_loss
                new_loss = 0
        
        # Tax Exemption Rule: Operation total <= 20k is exempt
        if total_operation_value > 20000:
            tax = total_profit * 0.20

    else:
        # Loss scenario: Add loss to accumulator
        new_loss += abs(total_profit)

    new_quantity = state.quantity - quantity
    
    # If sold everything, WAP resets to 0.0 (cleaner state), otherwise keeps old WAP
    new_wap = 0.0 if new_quantity == 0 else state.weighted_avg_price

    return PortfolioState(
        quantity=new_quantity,
        weighted_avg_price=new_wap,
        accumulated_loss=new_loss
    ), tax

def process_operation(state: PortfolioState, operation: Dict[str, Any]) -> Tuple[PortfolioState, float]:
    op_type = operation['operation']
    unit_cost = float(operation['unit-cost'])
    quantity = int(operation['quantity'])

    if op_type == 'buy':
        return handle_buy(state, quantity, unit_cost)
    elif op_type == 'sell':
        return handle_sell(state, quantity, unit_cost)
    
    # Fallback for unknown operations (returns same state, 0 tax)
    return state, 0.0

def calculate_taxes(operations: List[Dict[str, Any]]) -> List[Dict[str, float]]:
    current_state = PortfolioState()
    results = []

    for op in operations:
        current_state, tax = process_operation(current_state, op)
        results.append({"tax": round(tax, 2)})
    
    return results

def main():
    for line in sys.stdin:
        if not line:
            break
        
        try:
            operations = json.loads(line)
            output = calculate_taxes(operations)
            print(json.dumps(output))
        except json.JSONDecodeError:
            continue

if __name__ == "__main__":
    main()