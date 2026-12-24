"""Simplified lessee cost-model schedules with fixed monthly payments."""
import math
import pandas as pd
from loan_calculator import monthly_rate, number, term_months


def lease_schedule(monthly_rent, months, annual_pct, *, escalation_pct=0,
                   escalation_every=12, timing="arrears", direct_costs=0,
                   restoration_pv=0, incentives=0, convention="nominal"):
    rent = number(monthly_rent, "Monthly rent", positive=True)
    n = term_months(months)
    interval = term_months(escalation_every)
    esc = number(escalation_pct, "Escalation percentage") / 100
    if esc > 1:
        raise ValueError("Escalation must not exceed 100%.")
    if timing not in {"arrears", "advance"}:
        raise ValueError("Timing must be arrears or advance.")
    r = monthly_rate(annual_pct, convention)
    direct = number(direct_costs, "Initial direct costs")
    restoration = number(restoration_pv, "Restoration present value")
    incentives = number(incentives, "Commencement incentive")
    rents = [rent * (1 + esc) ** (i // interval) for i in range(n)]
    if not all(math.isfinite(p) for p in rents):
        raise ValueError("Payments exceed numerical range.")
    prepaid = rents[0] if timing == "advance" else 0
    due = [(i if timing == "advance" else i + 1, p) for i, p in enumerate(rents)]
    liability = math.fsum(p / (1 + r) ** t for t, p in due if t > 0)
    rou = liability + prepaid + direct + restoration - incentives
    if rou < 0:
        raise ValueError("Incentives exceed the modeled initial asset cost.")
    dep = rou / n
    bal, asset = liability, rou
    rows = []
    # Payments at boundaries t=1...n; advance at t=0 is excluded from liability.
    remaining = dict((t, p) for t, p in due if t > 0)
    for month in range(1, n + 1):
        interest = bal * r
        payment = remaining.get(month, 0.0)
        principal = payment - interest
        end = bal + interest - payment
        if abs(end) <= max(1e-8, liability * 1e-12):
            end = 0.0
        asset_end = max(0, asset - dep) if month != n else 0.0
        rows.append((month, bal, interest, payment, principal, end, asset, dep, asset_end))
        bal, asset = end, asset_end
    df = pd.DataFrame(rows, columns=["month", "opening_liability", "interest", "payment", "principal_reduction", "closing_liability", "opening_rou", "depreciation", "closing_rou"])
    return {"initial_liability": liability, "initial_rou": rou, "commencement_payment": prepaid,
            "total_interest": float(df.interest.sum()), "monthly_depreciation": dep, "schedule": df}


def refundable_deposit(face_value, months, annual_pct, convention="nominal"):
    """Assumes one fully refundable interest-free deposit paid today, returned at maturity."""
    face = number(face_value, "Deposit")
    n = term_months(months)
    r = monthly_rate(annual_pct, convention)
    pv = face / (1 + r) ** n
    rows, bal = [], pv
    for month in range(1, n + 1):
        end = face if month == n else bal * (1 + r)
        income = end - bal
        rows.append((month, bal, income, end))
        bal = end
    return {"initial_fair_value": pv, "initial_discount": face - pv,
            "schedule": pd.DataFrame(rows, columns=["month", "opening", "interest_income", "closing_before_refund"])}
