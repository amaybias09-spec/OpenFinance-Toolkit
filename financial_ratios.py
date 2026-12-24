"""Financial ratios; missing or zero denominators are explicitly undefined."""
import math

FIELDS = {
    "revenue": 1000000, "cogs": 600000, "ebit": 180000, "interest": 30000,
    "net_income": 110000, "current_assets": 400000, "inventory": 100000,
    "current_liabilities": 200000, "debt": 300000, "equity": 500000,
    "assets": 900000, "opening_assets": 800000, "opening_equity": 450000,
}


def ratios(values):
    missing = set(FIELDS) - values.keys()
    if missing:
        raise ValueError("Missing fields: " + ", ".join(sorted(missing)))
    v = {k: float(values[k]) for k in FIELDS}
    if not all(math.isfinite(x) for x in v.values()):
        raise ValueError("Inputs must be finite.")
    def div(a, b, positive=False):
        return None if b == 0 or (positive and b < 0) else a / b
    return {
        "Gross margin (%)": div(100 * (v["revenue"] - v["cogs"]), v["revenue"], True),
        "Operating margin (%)": div(100 * v["ebit"], v["revenue"], True),
        "Net margin (%)": div(100 * v["net_income"], v["revenue"], True),
        "Current ratio (x)": div(v["current_assets"], v["current_liabilities"], True),
        "Quick ratio (x)": div(v["current_assets"] - v["inventory"], v["current_liabilities"], True),
        "Debt/equity (x)": div(v["debt"], v["equity"], True),
        "Interest coverage (x)": div(v["ebit"], v["interest"], True),
        "ROA (%)": div(100 * v["net_income"], (v["assets"] + v["opening_assets"]) / 2, True),
        "ROE (%)": div(100 * v["net_income"], (v["equity"] + v["opening_equity"]) / 2, True),
        "Asset turnover (x)": div(v["revenue"], (v["assets"] + v["opening_assets"]) / 2, True),
    }
