import pytest

from main import (
    PortfolioState,
    handle_buy,
    handle_sell,
    calculate_taxes,
)


def test_handle_buy_updates_weighted_avg_price():
    state = PortfolioState(quantity=10, weighted_avg_price=100.0, accumulated_loss=300.0)

    new_state, tax = handle_buy(state, quantity=10, unit_cost=200.0)

    assert tax == 0.0
    assert new_state.quantity == 20
    assert new_state.weighted_avg_price == pytest.approx(150.0)
    assert new_state.accumulated_loss == 300.0


def test_handle_sell_profit_below_threshold_no_tax():
    state = PortfolioState(quantity=100, weighted_avg_price=100.0, accumulated_loss=0.0)

    new_state, tax = handle_sell(state, quantity=50, unit_cost=150.0)

    assert tax == 0.0
    assert new_state.quantity == 50
    assert new_state.weighted_avg_price == 100.0
    assert new_state.accumulated_loss == 0.0


def test_handle_sell_applies_loss_carryover_and_tax_when_threshold_exceeded():
    state = PortfolioState(quantity=1000, weighted_avg_price=10.0, accumulated_loss=5000.0)

    new_state, tax = handle_sell(state, quantity=500, unit_cost=60.0)

    assert tax == pytest.approx(4000.0)
    assert new_state.quantity == 500
    assert new_state.weighted_avg_price == 10.0
    assert new_state.accumulated_loss == 0.0


def test_handle_sell_records_losses_and_resets_weighted_avg_when_empty():
    state = PortfolioState(quantity=100, weighted_avg_price=20.0, accumulated_loss=0.0)

    new_state, tax = handle_sell(state, quantity=100, unit_cost=10.0)

    assert tax == 0.0
    assert new_state.quantity == 0
    assert new_state.weighted_avg_price == 0.0
    assert new_state.accumulated_loss == pytest.approx(1000.0)


def test_calculate_taxes_simple_sequence():
    operations = [
        {"operation": "buy", "unit-cost": 10.0, "quantity": 1000},
        {"operation": "sell", "unit-cost": 40.0, "quantity": 1000},
        {"operation": "buy", "unit-cost": 5.0, "quantity": 500},
        {"operation": "sell", "unit-cost": 15.0, "quantity": 500},
    ]

    taxes = calculate_taxes(operations)

    assert taxes == [
        {"tax": 0.0},
        {"tax": 6000.0},
        {"tax": 0.0},
        {"tax": 0.0},
    ]
