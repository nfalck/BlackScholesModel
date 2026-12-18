import sys
import json
import math
import datetime as dt
from pathlib import Path

import numpy as np
import pandas as pd

# Allow imports from the project root
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from blackscholes import BlackScholes

DATA_DIR = ROOT / "data" / "demo"
VALUATION_DATE = dt.date(2026, 12, 18)

# Synthetic market inputs
UNDERLYINGS = {
    "AAPL": {"spot": 250.0, "vol": 0.25},
    "MSFT": {"spot": 500.0, "vol": 0.28}
}

# Maturity in days and corresponding risk-free rate
MATURITIES = {
    30: 0.035,
    90: 0.036,
    180: 0.038
}


def generate_option_chain(ticker, spot, base_vol, expiry, T, r):
    """
    Generate synthetic call and put prices with volatility skew.
    """
    bs = BlackScholes(ticker=ticker, expiry=expiry)
    strikes = np.linspace(spot * 0.80, spot * 1.20, 17)

    options = []

    for strike in strikes:
        strike = round(float(strike), 2)
        moneyness = strike / spot

        # Introduce downside skew and curvature
        vol = base_vol - 0.10 * (moneyness - 1) + 0.20 * (moneyness - 1)**2

        prices = bs.call_and_put_price(S=spot, K=strike, T=T, r=r, vol=vol)

        # Wider spreads and lower liquidity away from ATM
        spread_pct = 0.02 + 0.30 * abs(moneyness - 1)
        open_interest = int(2000 * math.exp(-10 * abs(moneyness - 1)))
        volume = int(open_interest * 0.10)

        for otype in ("call", "put"):
            price = prices[otype]

            bid = round(price * (1 - spread_pct / 2), 6)
            ask = round(price * (1 + spread_pct / 2), 6)
            mid = (bid + ask) / 2

            expiry_code = dt.date.fromisoformat(expiry).strftime("%y%m%d")
            strike_code = f"{round(strike * 1000):08d}"
            contract_symbol = f"{ticker}{expiry_code}{otype[0].upper()}{strike_code}"

            options.append({
                "ticker": ticker,
                "expiry": expiry,
                "otype": otype,
                "contractSymbol": contract_symbol,
                "strike": strike,
                "spot": spot,
                "bid": bid,
                "ask": ask,
                "mid": mid,
                "lastPrice": round(price, 6),
                "volume": volume,
                "openInterest": open_interest,
                "impliedVolatility": vol,
                "T": T,
                "moneyness": moneyness,
                "log_moneyness": math.log(moneyness)
            })

    return pd.DataFrame(options)


def generate_demo_data():
    """
    Generate and save synthetic market data for demo mode.
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    spots = []
    rates = []
    chains = []

    # Generate risk-free rates for each maturity
    for days, r in MATURITIES.items():
        expiry = (VALUATION_DATE + dt.timedelta(days=days)).isoformat()

        rates.append({
            "expiry": expiry,
            "T": days / 365,
            "rate": r
        })

    # Generate underlying prices and option chains
    for ticker, inputs in UNDERLYINGS.items():
        spot = inputs["spot"]
        base_vol = inputs["vol"]

        spots.append({"ticker": ticker, "spot": spot})

        for days, r in MATURITIES.items():
            expiry = (VALUATION_DATE + dt.timedelta(days=days)).isoformat()
            T = days / 365

            chain = generate_option_chain(ticker, spot, base_vol, expiry, T, r)
            chains.append(chain)

    options = pd.concat(chains, ignore_index=True)

    # Save market data
    pd.DataFrame(spots).to_csv(DATA_DIR / "spot_prices.csv", index=False)
    pd.DataFrame(rates).to_csv(DATA_DIR / "risk_free_rates.csv", index=False)
    options.to_csv(DATA_DIR / "option_chains.csv", index=False)

    # Create an example portfolio using the 90-day expiry
    expiry = (VALUATION_DATE + dt.timedelta(days=90)).isoformat()

    portfolio = pd.DataFrame([
        {"ticker": "AAPL", "otype": "call", "strike": 250.0,
         "expiry": expiry, "quantity": 10, "multiplier": 100},

        {"ticker": "AAPL", "otype": "put", "strike": 237.5,
         "expiry": expiry, "quantity": -5, "multiplier": 100},

        {"ticker": "MSFT", "otype": "call", "strike": 500.0,
         "expiry": expiry, "quantity": 3, "multiplier": 100}
    ])

    portfolio.to_csv(DATA_DIR / "default_portfolio.csv", index=False)

    # Save dataset information
    metadata = {
        "source": "synthetic_black_scholes",
        "valuation_date": VALUATION_DATE.isoformat(),
        "tickers": list(UNDERLYINGS.keys()),
        "number_of_contracts": len(options),
        "description": "Synthetic market data for demonstration purposes."
    }

    with open(DATA_DIR / "metadata.json", "w") as file:
        json.dump(metadata, file, indent=4)

    print("Demo data generated successfully.")
    print(f"Number of option contracts: {len(options)}")
    print(f"Data saved to: {DATA_DIR}")


if __name__ == "__main__":
    generate_demo_data()