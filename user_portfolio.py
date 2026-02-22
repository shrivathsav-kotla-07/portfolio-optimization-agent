import pandas as pd

def load_user_portfolio():
    return pd.DataFrame([
        {
            "bond_name": "UST_2Y",
            "face_value": 100.0,
            "coupon": 0.045,
            "market_yield": 0.045,
            "maturity_years": 2,
            "weight": 0.40
        },
        {
            "bond_name": "UST_5Y",
            "face_value": 100.0,
            "coupon": 0.055,
            "market_yield": 0.055,
            "maturity_years": 5,
            "weight": 0.35
        },
        {
            "bond_name": "UST_10Y",
            "face_value": 100.0,
            "coupon": 0.062,
            "market_yield": 0.062,
            "maturity_years": 10,
            "weight": 0.25
        }
    ])
