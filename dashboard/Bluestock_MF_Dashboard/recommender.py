"""
recommender.py
Simple Mutual Fund Recommender based on investor risk appetite.

Usage:
    python recommender.py
    python recommender.py --risk High --n 5
"""
import argparse
import pandas as pd

FUND_PERF_PATH = "Bluestock_MF_Dashboard/fund_performance.csv"

# Map a coarse investor risk appetite to the fund-level risk_grade
# values present in fund_performance.csv
RISK_MAP = {
    "Low": ["Low"],
    "Moderate": ["Moderate", "Moderately High"],
    "High": ["High", "Very High"],
}


def load_fund_performance(path: str = FUND_PERF_PATH) -> pd.DataFrame:
    return pd.read_csv(path)


def recommend_funds(risk_appetite: str, n: int = 3, perf_df: pd.DataFrame = None) -> pd.DataFrame:
    """
    Return the top `n` funds ranked by Sharpe ratio whose risk_grade
    matches the requested investor risk appetite.

    Parameters
    ----------
    risk_appetite : str
        One of 'Low', 'Moderate', 'High' (case-insensitive).
    n : int
        Number of recommendations to return (default 3).
    perf_df : pd.DataFrame, optional
        Pre-loaded fund_performance dataframe. If not given, it is
        loaded from FUND_PERF_PATH.
    """
    risk_appetite = risk_appetite.strip().title()
    if perf_df is None:
        perf_df = load_fund_performance()

    grades = RISK_MAP.get(risk_appetite)
    if grades is None:
        raise ValueError(
            f"risk_appetite must be one of {list(RISK_MAP)}, got '{risk_appetite}'"
        )

    subset = perf_df[perf_df["risk_grade"].isin(grades)]
    top = subset.sort_values("sharpe_ratio", ascending=False).head(n)

    return top[[
        "scheme_name", "category", "risk_grade", "sharpe_ratio",
        "return_3yr_pct", "return_5yr_pct", "std_dev_ann_pct", "expense_ratio_pct",
    ]].reset_index(drop=True)


def print_recommendation(risk_appetite: str, n: int = 3):
    table = recommend_funds(risk_appetite, n)
    print(f"\nTop {n} Fund Recommendations for '{risk_appetite}' Risk Appetite")
    print("=" * 70)
    if table.empty:
        print("No funds found for this risk grade.")
        return
    print(table.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Mutual Fund Recommender")
    parser.add_argument("--risk", default=None,
                         help="Risk appetite: Low / Moderate / High")
    parser.add_argument("--n", type=int, default=3,
                         help="Number of funds to recommend (default 3)")
    args = parser.parse_args()

    if args.risk:
        print_recommendation(args.risk, args.n)
    else:
        # Demo: print recommendations for all three risk appetites
        for risk in ["Low", "Moderate", "High"]:
            print_recommendation(risk, args.n)
