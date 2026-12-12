from stock_intelligence.research_universe import screen_midcap_universe

class FakeMarket:
    rows = {
        "AAA": {"market_cap": 5_000_000_000, "avg_volume": 300_000, "name": "A"},
        "BBB": {"market_cap": 15_000_000_000, "avg_volume": 500_000, "name": "B"},
        "CCC": {"market_cap": 4_000_000_000, "avg_volume": 50_000, "name": "C"},
        "DDD": {"market_cap": None, "avg_volume": None},
    }
    def market_metadata(self, ticker):
        return self.rows[ticker]

def test_midcap_screen_records_eligible_and_rejected():
    result = screen_midcap_universe(["AAA", "BBB", "CCC", "DDD", "AAA"], FakeMarket())
    assert [row["ticker"] for row in result["eligible"]] == ["AAA"]
    assert len(result["rejected"]) == 3
    assert result["criteria"]["min_market_cap"] == 2_000_000_000
