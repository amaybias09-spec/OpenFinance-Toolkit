"""Run locally with: streamlit run app.py"""
from pathlib import Path
import pandas as pd
import streamlit as st
from loan_calculator import loan_schedule
from lease_accounting import lease_schedule, refundable_deposit
from reconciliation import read_table, reconcile, excel_bytes
from financial_ratios import FIELDS, ratios

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="OpenFinance Toolkit", page_icon="📊", layout="wide")
st.title("OpenFinance Toolkit")
st.caption("Open-source finance calculations • transparent schedules • local-first")
page = st.sidebar.radio("Workspace", ["Loan calculator", "Lease accounting", "Refundable deposit", "Reconciliation", "Financial ratios"])
currency = st.sidebar.selectbox("Display currency (no conversion)", ["INR", "USD", "EUR", "GBP", "Units"])
st.sidebar.caption("Use consistent monetary units. Estimates only; validate against your contracts and accounting policies.")
def money(x):
    return f"{currency} {x:,.2f}"
def downloads(df, name):
    st.download_button("Download Excel", excel_bytes({"Results": df}), file_name=name+".xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", key=name)
def rate_inputs():
    c1, c2 = st.columns(2)
    rate = c1.number_input("Annual rate (%)", min_value=0.0, max_value=100.0, value=9.0, step=0.25)
    convention = c2.selectbox("Annual rate convention", ["nominal", "effective"], help="Nominal: annual rate ÷ 12; effective: monthly equivalent of annual compounding.")
    return rate, convention
try:
    if page == "Loan calculator":
        st.header("Loan amortization")
        c1,c2,c3 = st.columns(3)
        amount = c1.number_input("Principal", min_value=0.01, value=1000000.0)
        months = c2.number_input("Term (months)", min_value=1, max_value=1200, value=60)
        extra = c3.number_input("Extra monthly principal", min_value=0.0, value=0.0)
        rate, convention = rate_inputs()
        result = loan_schedule(amount, rate, months, extra, convention)
        cols = st.columns(4)
        cols[0].metric("Scheduled EMI", money(result["emi"]))
        cols[1].metric("Total interest", money(result["total_interest"]))
        cols[2].metric("Total paid", money(result["total_payment"]))
        cols[3].metric("Months to repay", result["months_paid"])
        df = result["schedule"]
        st.line_chart(df.set_index("month")[["closing"]])
        st.dataframe(df.round(2), width="stretch", hide_index=True)
        downloads(df.round(2), "loan_schedule")
    elif page == "Lease accounting":
        st.header("Lessee lease liability & right-of-use asset")
        c1,c2,c3 = st.columns(3)
        rent = c1.number_input("Monthly fixed rent", min_value=0.01, value=50000.0)
        months = c2.number_input("Lease term (months)", min_value=1, max_value=1200, value=36)
        timing = c3.selectbox("Payment timing", ["arrears", "advance"])
        rate, convention = rate_inputs()
        with st.expander("Escalation and commencement adjustments"):
            a,b=st.columns(2)
            escalation=a.number_input("Contractual escalation (%)", 0.0, 100.0, 5.0)
            interval=b.number_input("Escalation every (months)", 1, 1200, 12)
            a,b,c=st.columns(3)
            direct=a.number_input("Qualifying initial direct costs", min_value=0.0,value=0.0)
            restoration=b.number_input("Restoration obligation PV", min_value=0.0,value=0.0)
            incentives=c.number_input("Incentives received at commencement", min_value=0.0,value=0.0)
        result=lease_schedule(rent, months, rate, escalation_pct=escalation, escalation_every=interval, timing=timing, direct_costs=direct, restoration_pv=restoration, incentives=incentives, convention=convention)
        cols=st.columns(4)
        for col, label, key in zip(cols, ["Initial liability", "Initial ROU", "Depreciation/month", "Payment at commencement"], ["initial_liability", "initial_rou", "monthly_depreciation", "commencement_payment"]):
            col.metric(label,money(result[key]))
        df=result["schedule"]
        st.caption("Periods end at monthly boundaries. Advance payment at commencement is outside opening liability. Straight-line ROU depreciation assumes no ownership transfer or impairment.")
        st.line_chart(df.set_index("month")[["closing_liability","closing_rou"]])
        st.dataframe(df.round(2),width="stretch",hide_index=True)
        downloads(df.round(2),"lease_schedule")
    elif page == "Refundable deposit":
        st.header("Interest-free refundable deposit")
        c1,c2=st.columns(2)
        face=c1.number_input("Refundable face amount", min_value=0.0,value=300000.0)
        months=c2.number_input("Refund after months",1,1200,36)
        rate,convention=rate_inputs()
        result=refundable_deposit(face,months,rate,convention)
        a,b=st.columns(2)
        a.metric("Initial present value",money(result["initial_fair_value"]))
        b.metric("Initial discount",money(result["initial_discount"]))
        st.caption("The discount may affect the related transaction's accounting; this tool does not determine classification or credit impairment.")
        df=result["schedule"]
        st.dataframe(df.round(2),width="stretch",hide_index=True)
        downloads(df.round(2),"deposit_schedule")
    elif page == "Reconciliation":
        st.header("Excel / CSV reconciliation")
        st.caption("Compare exact references after trimming whitespace; duplicates are aggregated but always flagged for review. First sheet only for Excel uploads.")
        demo=st.checkbox("Use synthetic sample data",value=True)
        if demo:
            left=read_table(ROOT/"sample_ledger.csv")
            right=read_table(ROOT/"sample_bank.csv")
            a,b=st.columns(2)
            a.download_button("Sample ledger XLSX",excel_bytes({"Ledger":left}),"sample_ledger.xlsx")
            b.download_button("Sample bank XLSX",excel_bytes({"Bank":right}),"sample_bank.xlsx")
        else:
            a,b=st.columns(2)
            lf=a.file_uploader("Ledger / left",type=["csv","xlsx"])
            rf=b.file_uploader("Statement / right",type=["csv","xlsx"])
            if lf is None or rf is None:
                st.info("Upload both files."); st.stop()
            left,right=read_table(lf),read_table(rf)
        if len(left.columns)<2 or len(right.columns)<2:
            st.error("Each table needs at least two columns."); st.stop()
        a,b,c,d=st.columns(4)
        lk=a.selectbox("Left reference",left.columns)
        la=b.selectbox("Left amount",left.columns,index=1)
        rk=c.selectbox("Right reference",right.columns)
        ra=d.selectbox("Right amount",right.columns,index=1)
        tolerance=st.number_input("Absolute comparison tolerance",min_value=0.0,value=0.01,format="%.4f")
        df=reconcile(left,right,lk,la,rk,ra,tolerance)
        a,b,c=st.columns(3)
        a.metric("Left total",money(df.left.sum()))
        b.metric("Right total",money(df.right.sum()))
        c.metric("Net difference",money(df.difference.sum()))
        st.bar_chart(df.status.value_counts())
        selected=st.multiselect("Filter displayed statuses",list(df.status.unique()),default=list(df.status.unique()))
        st.dataframe(df[df.status.isin(selected)],width="stretch",hide_index=True)
        downloads(df,"reconciliation_results")
    else:
        st.header("Financial ratios")
        st.caption("Use one period's income statement and comparable balance-sheet dates. Enter COGS and interest as positive expenses.")
        values={}
        cols=st.columns(3)
        for i,(name,default) in enumerate(FIELDS.items()):
            values[name]=cols[i%3].number_input(name.replace("_"," ").title(),value=float(default))
        results=ratios(values)
        df=pd.DataFrame({"Ratio":results.keys(),"Value":results.values()})
        st.dataframe(df.round(2),width="stretch",hide_index=True)
        st.caption("Blank = undefined or nonpositive denominator. ROA and ROE use average opening/closing balances. Quick ratio excludes inventory only.")
        downloads(df.round(4),"financial_ratios")
except (ValueError, OverflowError, TypeError, OSError, KeyError) as exc:
    st.error(str(exc))
