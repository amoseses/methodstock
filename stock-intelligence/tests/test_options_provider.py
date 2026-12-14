from datetime import datetime, timezone
from stock_intelligence.options_provider import AlpacaOptionsData


def test_snapshot_quote_parsing_does_not_require_open_interest():
    snapshot = {
        "symbol": "TEST270212C00100000",
        "latestQuote": {
            "bp": 1.90, "ap": 2.00,
            "t": "2027-01-05T15:00:00Z"
        },
        "greeks": {"delta": 0.51},
    }
    quote = AlpacaOptionsData._quote(snapshot)
    assert quote["bid"] == 1.90
    assert quote["ask"] == 2.00
    assert quote["open_interest"] is None


def test_option_quote_rejects_crossed_or_missing_timestamp():
    assert AlpacaOptionsData._quote({
        "symbol": "TEST270212C00100000",
        "latestQuote": {"bp": 2.10, "ap": 2.00, "t": "2027-01-05T15:00:00Z"}
    }) is None
    assert AlpacaOptionsData._quote({
        "symbol": "TEST270212C00100000",
        "latestQuote": {"bp": 1.90, "ap": 2.00}
    }) is None


def test_standard_contract_metadata_requires_100_share_single_equity_deliverable():
    valid = {
        "multiplier": "100",
        "size": "100",
        "deliverables": [{
            "type": "equity", "symbol": "TEST", "amount": "100",
            "delayed_settlement": False
        }]
    }
    assert AlpacaOptionsData.is_standard_contract(valid, "TEST")
    adjusted = {
        "multiplier": "100",
        "size": "100",
        "deliverables": [{
            "type": "equity", "symbol": "TEST", "amount": "50",
            "delayed_settlement": False
        }]
    }
    assert not AlpacaOptionsData.is_standard_contract(adjusted, "TEST")
    mixed = {
        "multiplier": "100",
        "size": "100",
        "deliverables": [
            {"type": "equity", "symbol": "TEST", "amount": "100", "delayed_settlement": False},
            {"type": "cash", "symbol": "USD", "amount": "10", "delayed_settlement": False}
        ]
    }
    assert not AlpacaOptionsData.is_standard_contract(mixed, "TEST")
