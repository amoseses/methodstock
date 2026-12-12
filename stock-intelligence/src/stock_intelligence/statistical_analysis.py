"""Descriptive statistics and paired comparisons for aligned daily returns."""
import numpy as np
import pandas as pd

def daily_strategy_returns(equity):
    required = {"timestamp", "strategy", "equity"}
    missing = required - set(equity.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    frame = equity.copy()
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True)
    frame = frame.sort_values("timestamp")
    # A scan can contain many ticker rows per session; retain the final portfolio
    # equity snapshot for each strategy/session before calculating daily returns.
    frame = frame.drop_duplicates(subset=["timestamp", "strategy"], keep="last")
    frame["return"] = frame.groupby("strategy")["equity"].pct_change()
    return frame.dropna(subset=["return"])

def compare_strategies(equity):
    returns = daily_strategy_returns(equity)
    metrics = []
    for strategy, group in returns.groupby("strategy"):
        values = group["return"].astype(float)
        metrics.append({"strategy": strategy, "observations": int(values.count()),
            "mean_daily_return_pct": float(values.mean() * 100),
            "std_daily_return_pct": float(values.std(ddof=1) * 100) if len(values) > 1 else None,
            "win_day_pct": float((values > 0).mean() * 100),
            "cumulative_return_pct": float(((1 + values).prod() - 1) * 100)})
    pivot = returns.pivot_table(index="timestamp", columns="strategy", values="return", aggfunc="last")
    comparisons = []
    try:
        from scipy.stats import ttest_rel, wilcoxon
    except ImportError:
        ttest_rel = wilcoxon = None
    for left, right in (("news", "technical"), ("news", "combined"), ("technical", "combined")):
        if left not in pivot or right not in pivot:
            continue
        pair = pivot[[left, right]].dropna()
        a, b = pair[left].to_numpy(), pair[right].to_numpy()
        item = {"strategy_a": left, "strategy_b": right, "paired_observations": len(pair),
                "mean_paired_difference_pct": float(np.mean(a-b)*100) if len(pair) else None}
        if len(pair) >= 2 and ttest_rel:
            test = ttest_rel(a, b)
            item.update({"paired_t_statistic": float(test.statistic), "paired_t_pvalue": float(test.pvalue)})
        else:
            item.update({"paired_t_statistic": None, "paired_t_pvalue": None})
        if len(pair) >= 2 and wilcoxon and not np.allclose(a-b, 0):
            test = wilcoxon(a, b)
            item.update({"wilcoxon_statistic": float(test.statistic), "wilcoxon_pvalue": float(test.pvalue)})
        else:
            item.update({"wilcoxon_statistic": None, "wilcoxon_pvalue": None})
        comparisons.append(item)
    return pd.DataFrame(metrics), pd.DataFrame(comparisons)

def maximum_drawdown(equity_values):
    values = np.asarray(list(equity_values), dtype=float)
    if not values.size:
        return 0.0
    peaks = np.maximum.accumulate(values)
    drawdowns = np.divide(values-peaks, peaks, out=np.zeros_like(values), where=peaks != 0)
    return float(drawdowns.min() * 100)
