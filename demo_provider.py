import datetime as dt
import json
from pathlib import Path

import pandas as pd


DATA_DIR = Path(__file__).resolve().parent / "data" / "demo"


def get_demo_valuation_date() -> dt.date:
    """
    Retrieve the fixed valuation date of the demo dataset.
    """
    with open(DATA_DIR / "metadata.json") as file:
        metadata = json.load(file)

    return dt.date.fromisoformat(metadata["valuation_date"])


def get_demo_tickers() -> list[str]:
    """
    Retrieve the available tickers in demo mode.
    """
    data = pd.read_csv(DATA_DIR / "spot_prices.csv")

    return data["ticker"].tolist()


def get_demo_underlying_price(ticker: str) -> float:
    """
    Retrieve the synthetic underlying price for a ticker.
    """
    ticker = ticker.strip().upper()

    data = pd.read_csv(DATA_DIR / "spot_prices.csv")
    data = data[data["ticker"] == ticker]

    if data.empty:
        raise ValueError(f"No demo market data found for {ticker}.")

    return float(data["spot"].iloc[0])


def get_demo_risk_free_rate(T: float) -> float:
    """
    Retrieve the synthetic risk-free rate for a given maturity.
    """
    if T <= 0:
        raise ValueError("Time to expiration must be positive.")

    data = pd.read_csv(DATA_DIR / "risk_free_rates.csv")

    # Find the closest available maturity
    index = (data["T"] - T).abs().idxmin()

    return float(data.loc[index, "rate"])


def get_demo_expiries(ticker: str) -> list[str]:
    """
    Retrieve available demo expiration dates for a ticker.
    """
    ticker = ticker.strip().upper()

    data = pd.read_csv(DATA_DIR / "option_chains.csv")
    data = data[data["ticker"] == ticker]

    if data.empty:
        raise ValueError(f"No demo expirations found for {ticker}.")

    return sorted(data["expiry"].unique().tolist())


def get_demo_option_chain(ticker: str, expiry: str) -> pd.DataFrame:
    """
    Retrieve the synthetic call and put chain for one expiry.
    """
    ticker = ticker.strip().upper()

    data = pd.read_csv(DATA_DIR / "option_chains.csv")

    options = data[
        (data["ticker"] == ticker)
        & (data["expiry"] == expiry)
    ]

    if options.empty:
        raise ValueError(f"No demo option chain for {ticker}, {expiry}.")

    return options.reset_index(drop=True)


def get_demo_portfolio() -> pd.DataFrame:
    """
    Retrieve the default portfolio for demo mode.
    """
    return pd.read_csv(DATA_DIR / "default_portfolio.csv")