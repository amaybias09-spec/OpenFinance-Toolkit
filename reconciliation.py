"""Auditable exact-key reconciliation with explicit duplicate/missing-key handling."""
import io
import math
from pathlib import Path
import pandas as pd


def read_table(file, filename=None):
    name = filename or getattr(file, "name", str(file))
    ext = Path(name).suffix.lower()
    if ext == ".csv":
        return pd.read_csv(file, dtype=str, keep_default_na=False)
    if ext == ".xlsx":
        return pd.read_excel(file, dtype=str, keep_default_na=False, engine="openpyxl")
    raise ValueError("Upload a CSV or XLSX file.")


def _prepare(frame, key, amount, side):
    if frame.columns.duplicated().any():
        raise ValueError(f"{side}: duplicate column headings.")
    if key == amount or key not in frame or amount not in frame:
        raise ValueError(f"{side}: select distinct reference and amount columns.")
    keys = frame[key].fillna("").astype(str).str.strip()
    amounts = pd.to_numeric(frame[amount], errors="coerce")
    valid = amounts.map(lambda x: math.isfinite(float(x)) if pd.notna(x) else False)
    if not valid.all():
        raise ValueError(f"{side}: nonnumeric or blank amounts on data rows {(frame.index[~valid] + 2).tolist()[:10]}.")
    if (keys == "").any():
        raise ValueError(f"{side}: blank references are not allowed.")
    return pd.DataFrame({"reference": keys, side: amounts.astype(float)}).groupby("reference", sort=False).agg(
        **{side: (side, "sum"), f"{side}_rows": (side, "size")}).reset_index()


def reconcile(left, right, left_key="reference", left_amount="amount", right_key="reference",
              right_amount="amount", tolerance=0.01):
    tolerance = float(tolerance)
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("Tolerance must be finite and nonnegative.")
    a, b = _prepare(left, left_key, left_amount, "left"), _prepare(right, right_key, right_amount, "right")
    out = a.merge(b, on="reference", how="outer", indicator=True)
    for col in ["left", "right", "left_rows", "right_rows"]:
        out[col] = out[col].fillna(0)
    out["left_rows"] = out.left_rows.astype(int)
    out["right_rows"] = out.right_rows.astype(int)
    out["difference"] = out.left - out.right
    matched = out.difference.abs().le(tolerance + 1e-12)
    out["duplicate_review"] = (out.left_rows > 1) | (out.right_rows > 1)
    out["status"] = "Amount mismatch"
    out.loc[matched, "status"] = "Matched"
    out.loc[out._merge == "left_only", "status"] = "Only left"
    out.loc[out._merge == "right_only", "status"] = "Only right"
    out.loc[out.duplicate_review & (out._merge == "both"), "status"] = "Review duplicate"
    return out.drop(columns="_merge").sort_values("reference").reset_index(drop=True)


def excel_bytes(tables):
    """The application can export tables and create demo XLSX files in memory."""
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for name, df in tables.items():
            # Prevent untrusted references from becoming Excel formulas.
            safe = df.copy()
            for col in safe.select_dtypes(include=["object", "string"]).columns:
                safe[col] = safe[col].map(lambda x: "'" + x if isinstance(x, str) and x.startswith(("=", "+", "-", "@", "\t", "\r", "\n")) else x)
            safe.to_excel(writer, sheet_name=name[:31], index=False)
    return buffer.getvalue()
