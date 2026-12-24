"""Fixed-rate monthly loan amortization with optional extra principal."""
import math
import pandas as pd


def monthly_rate(annual_pct, convention="nominal"):
    """Convert a nonnegative annual percentage into a monthly decimal rate."""
    annual_pct = float(annual_pct)
    if not math.isfinite(annual_pct) or annual_pct < 0 or annual_pct > 100:
        raise ValueError("Annual rate must be between 0 and 100%.")
    if convention == "nominal":
        return annual_pct / 1200
    if convention == "effective":
        return math.expm1(math.log1p(annual_pct / 100) / 12)
    raise ValueError("Unknown rate convention.")


def number(value, name, *, positive=False):
    value = float(value)
    if not math.isfinite(value) or value < 0 or (positive and value == 0):
        raise ValueError(f"{name} must be finite and {'positive' if positive else 'nonnegative'}.")
    return value


def term_months(value):
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 1200:
        raise ValueError("Term must be a whole number from 1 to 1200 months.")
    return value


def loan_schedule(principal, annual_pct, months, extra=0, convention="nominal"):
    principal = number(principal, "Principal", positive=True)
    extra = number(extra, "Extra principal")
    months = term_months(months)
    r = monthly_rate(annual_pct, convention)
    emi = principal / months if r == 0 else principal * r / (-math.expm1(-months * math.log1p(r)))
    balance = principal
    records = []
    for month in range(1, months + 1):
        interest = balance * r
        scheduled = min(emi, balance + interest)
        extra_paid = min(extra, max(0, balance + interest - scheduled))
        payment = scheduled + extra_paid
        principal_paid = payment - interest
        closing = max(0, balance - principal_paid)
        if month == months or closing < 1e-8:
            principal_paid = balance
            payment = balance + interest
            extra_paid = max(0, payment - scheduled)
            closing = 0.0
        records.append((month, balance, scheduled, extra_paid, payment, interest, principal_paid, closing))
        balance = closing
        if balance == 0:
            break
    frame = pd.DataFrame(records, columns=["month", "opening", "scheduled_payment", "extra_principal", "payment", "interest", "principal", "closing"])
    return {"emi": emi, "total_interest": float(frame.interest.sum()), "total_payment": float(frame.payment.sum()), "months_paid": len(frame), "schedule": frame}
