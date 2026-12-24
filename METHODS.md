# Calculation methods and limits

## Rate conventions
Monthly decimal rate r is annual percentage / 1200 for a nominal rate, or (1 + annual percentage / 100)^(1/12) − 1 for an effective annual rate. A zero rate is allowed.

## Loan
For principal P, monthly rate r and n months, EMI = P × r / [1 − (1+r)^(-n)]; if r=0, EMI=P/n. Interest is opening balance × r; principal equals total payment minus interest. Optional extra payments reduce principal after the scheduled payment and stop when the balance is repaid.

Examples: 100,000 at 12% nominal for 12 months gives EMI 8,884.88; at 0% for 12 months a 12,000 loan costs 1,000 each month. No fees, date-specific accruals, floating rates, missed payments or prepayment charges.

## Lease
The initial liability equals the present value of modeled future fixed payments, excluding amounts paid at commencement. Scheduled rent escalations apply every specified number of months. Arrears first payment is one month after commencement. For advance payments the first rent is paid immediately and excluded from the liability; subsequent advance rents occur on monthly boundaries. Period rows represent elapsed months, with payments at their end boundary.

Modeled initial ROU = initial liability + modeled commencement rent + qualifying direct costs + present value of restoration obligation − incentives received at commencement. Depreciation is straight-line over the modeled lease term. Interest = opening liability × r; payment minus interest is principal reduction.

For rent 1,000 monthly in arrears, 12 months, 12% nominal, liability = sum of 1,000 / 1.01^m for m=1…12, approximately 11,255.08. With advance timing, the first 1,000 is outside liability and increases ROU cost. The final lease liability and ROU are expected to be zero within numerical tolerance.

Reference: IFRS 16, paragraphs 23–33 and 36, [IFRS Foundation standard overview](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-16-leases/). The simplified model is relevant to initial measurement concepts used in IFRS 16 / Ind AS 116 but does not implement the complete standards. Determine qualifying lease payments, actual discount rate, commencement, lease term, incentives and direct costs separately. No modifications, reassessment, variable index changes, extension options, purchase options, impairment, fair value, residual value guarantees, taxes or exemption determination. Straight-line depreciation over term assumes no ownership transfer and no reasonably certain purchase option.

## Deposit
One interest-free deposit returned in full at month n: present value = face / (1+r)^n. Interest income accrues at the selected monthly rate until repayment. For a 1,120 deposit at an effective 12% for 12 months, initial PV is 1,000 and total accretion 120. No ECL, fees, installments, early refund or determination of how the day-one difference is accounted for. Review applicable financial instrument and lease standards and agreement terms.

## Reconciliation
References are string identifiers, trimmed at both ends; matching is case-sensitive. Numeric-looking Excel references must be stored as text to preserve leading zeroes. An outer join retains both unmatched sides. Duplicate keys are grouped and flagged even if amounts agree. Difference = left aggregate − right aggregate. For both-side singletons, match when absolute difference ≤ tolerance (plus a tiny numerical allowance). Duplicate groups present on one side only remain only-left/right and carry the duplicate flag. Invalid references or amounts are rejected; amount inputs must be plain numeric values, no separators or currency symbols. Formula-looking text is escaped for XLSX export. This is not bank transaction matching by date/amount or a substitute for an audit.

## Financial ratios
- Gross margin = (revenue − COGS) / revenue × 100
- Operating margin = EBIT / revenue × 100
- Net margin = net income / revenue × 100
- Current ratio = current assets / current liabilities
- Quick ratio = (current assets − inventory) / current liabilities (simplified definition)
- Debt/equity = debt / closing equity
- Interest coverage = EBIT / interest expense
- ROA = net income / average opening and closing assets × 100
- ROE = net income / average opening and closing equity × 100
- Asset turnover = revenue / average assets

A zero or negative denominator returns undefined. Input data is not audited or balanced; unusual values may produce unusual ratios. Ratios are not annualized automatically.

## Verification
The automated suite uses independent known-value calculations, direct PV summations, amortization conservation, final balances, zero-rate and validation cases, and an Excel export/import round trip. Run `python -m unittest -v` after installing requirements. Display/export rounding is to two decimals for amounts and four for exported ratios; internal precision is not ledger-specific currency rounding.
