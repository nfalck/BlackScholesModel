from blackscholes import BlackScholes


# Implied Volatility Calculation
from blackscholes import BlackScholes


def implied_vol_newton(bs: BlackScholes, otype: str, market_price: float,
                       S: float, K: float, T: float, r: float,
                       initial_vol: float = 0.25, tol: float = 1e-8) -> float:
    """
    Calculate implied volatility using the Newton-Raphson method.
    """
    max_iter = 100
    old_vol = initial_vol
    otype = otype.lower()

    for i in range(max_iter):
        bs_results = bs.quote(S=S, T=T, r=r, K=K, vol=old_vol)

        theoretical_price = bs_results["prices"][otype]
        Cprime = bs_results["greeks"][otype]["Vega"]

        C = theoretical_price - market_price

        # Check convergence
        if abs(C) < tol:
            return old_vol

        # Safety check for vega
        if abs(Cprime) < 1e-12:
            raise ValueError("Vega too close to zero for Newton-Raphson.")

        new_vol = old_vol - C / Cprime

        # Safety check for volatility
        if new_vol <= 0:
            raise ValueError("Newton-Raphson produced non-positive volatility.")

        old_vol = new_vol

    raise ValueError("Newton-Raphson failed to converge.")