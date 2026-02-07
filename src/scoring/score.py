import numpy as np

def minmax(x):
    lo, hi = np.nanmin(x), np.nanmax(x)
    if hi - lo < 1e-9:
        return np.zeros_like(x)
    return (x - lo) / (hi - lo)

def score(df, wH=0.33, wF=0.33, wP=0.34):
    df = df.copy()

    # Normalize layers
    df["H"] = minmax(df["heat"])
    df["F"] = minmax(df["flood"])
    df["P"] = minmax(df["pollution"])

    # Overall need
    df["need"] = wH*df["H"] + wF*df["F"] + wP*df["P"]

    # Intervention suitability
    df["tree_score"] = 0.55*df["H"] + 0.35*df["P"] + 0.10*(1 - df["F"])
    df["roof_score"] = 0.50*df["H"] + 0.30*df["F"] + 0.20*df["P"]
    df["rain_score"] = 0.70*df["F"] + 0.20*df["H"] + 0.10*df["P"]

    return df