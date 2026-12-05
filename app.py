import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Retail Loan Origination & FOIR Engine", page_icon="🏛️", layout="wide")

st.title("🏛️ Retail Loan Origination & FOIR Offer Engine")
st.caption("Instant Pre-Sanction Eligibility • Deterministic FOIR & EMI Schedule • Auditable Sanction Letter")

# 1-Click Preset Scenarios for Recruiters / Instant Testing
st.subheader("⚡ Quick Test Scenarios (1-Click Presets)")
p1, p2, p3 = st.columns(3)
if p1.button("✅ Prime Salaried (Auto-Approve)", use_container_width=True):
    st.session_state.update({"name": "Aarav Sharma", "city": "Jaipur", "product": "Personal Loan", "cibil": 780, "income": 85000, "emis": 10000, "emp": "Salaried (MNC / Govt)", "req_amt": 450000, "tenure": 36, "roi": 12.5})
if p2.button("⚠️ High FOIR (Counter-Offer)", use_container_width=True):
    st.session_state.update({"name": "Neha Rathore", "city": "Jaipur", "product": "Consumer Durable EMI", "cibil": 715, "income": 45000, "emis": 14000, "emp": "Salaried (Private / MSME)", "req_amt": 400000, "tenure": 24, "roi": 15.0})
if p3.button("🚨 Low CIBIL (Policy Decline)", use_container_width=True):
    st.session_state.update({"name": "Vikram Meena", "city": "Kota", "product": "Two-Wheeler Loan", "cibil": 610, "income": 32000, "emis": 8000, "emp": "Self-Employed / Business", "req_amt": 110000, "tenure": 24, "roi": 18.5})

st.divider()
st.subheader("1️⃣ Applicant & Loan Request Details")
col1, col2, col3 = st.columns(3)

products = ["Personal Loan", "Consumer Durable EMI", "Two-Wheeler Loan", "Home / LAP Loan"]
emp_types = ["Salaried (MNC / Govt)", "Salaried (Private / MSME)", "Self-Employed / Business"]
tenures = [12, 24, 36, 48, 60, 84, 120]

with col1:
    applicant_name = st.text_input("Applicant Name", st.session_state.get("name", "Aarav Sharma"))
    city = st.text_input("City / Branch", st.session_state.get("city", "Jaipur"))
    loan_type = st.selectbox("Loan Product", products, index=products.index(st.session_state.get("product", "Personal Loan")))
    cibil_score = st.slider("CIBIL / Bureau Score", min_value=550, max_value=900, value=st.session_state.get("cibil", 780))

with col2:
    net_monthly_income = st.number_input("Net Monthly Income (₹)", min_value=10000, max_value=1000000, value=st.session_state.get("income", 85000), step=5000)
    existing_emis = st.number_input("Existing Monthly EMIs (₹)", min_value=0, max_value=500000, value=st.session_state.get("emis", 10000), step=1000)
    employment_type = st.selectbox("Employment Profile", emp_types, index=emp_types.index(st.session_state.get("emp", "Salaried (MNC / Govt)")))

with col3:
    requested_amount = st.number_input("Requested Loan Amount (₹)", min_value=10000, max_value=10000000, value=st.session_state.get("req_amt", 450000), step=25000)
    tenure_months = st.selectbox("Requested Tenure (Months)", tenures, index=tenures.index(st.session_state.get("tenure", 36)))
    annual_roi = st.number_input("Interest Rate (% p.a.)", min_value=7.0, max_value=36.0, value=st.session_state.get("roi", 12.5), step=0.5)

# Deterministic Origination Policy Engine
def calculate_emi(principal, annual_rate, months):
    if principal <= 0:
        return 0.0
    r = (annual_rate / 12) / 100
    return principal * r * ((1 + r) * months) / (((1 + r) * months) - 1)

def max_loan_from_emi(allowed_emi, annual_rate, months):
    if allowed_emi <= 0:
        return 0.0
    r = (annual_rate / 12) / 100
    return allowed_emi * (((1 + r) * months) - 1) / (r * ((1 + r) * months))

# Policy FOIR Cap based on CIBIL & Employment
if cibil_score >= 750 and net_monthly_income >= 50000:
    max_foir_cap = 0.60
elif cibil_score >= 680:
    max_foir_cap = 0.50
else:
    max_foir_cap = 0.40

if employment_type == "Self-Employed / Business":
    max_foir_cap = max(max_foir_cap - 0.05, 0.35)

proposed_emi = calculate_emi(requested_amount, annual_roi, tenure_months)
total_post_loan_emi = existing_emis + proposed_emi
actual_foir = (total_post_loan_emi / net_monthly_income) * 100

max_total_emi_allowed = net_monthly_income * max_foir_cap
available_emi_capacity = max(max_total_emi_allowed - existing_emis, 0)
max_eligible_loan = max_loan_from_emi(available_emi_capacity, annual_roi, tenure_months)

st.divider()
st.subheader("2️⃣ Pre-Sanction Underwriting & FOIR Scorecard")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Proposed New EMI", f"₹{proposed_emi:,.0f}/mo")
m2.metric("Post-Loan FOIR", f"{actual_foir:.1f}%", delta=f"Policy Cap: {max_foir_cap*100:.0f}%", delta_color="inverse")
m3.metric("Max Eligible Loan", f"₹{max_eligible_loan:,.0f}")
m4.metric("CIBIL Policy Tier", "Prime (≥750)" if cibil_score >= 750 else ("Standard (680-749)" if cibil_score >= 680 else "Sub-Prime (<680)"))

# Automated Origination Decision & Downloadable Sanction Memo
st.subheader("3️⃣ Automated Origination Decision")
decision_status = ""
sanctioned_amt = 0.0

if cibil_score < 650:
    decision_status = "AUTO-DECLINE (Bureau Policy)"
    st.error(f"*{decision_status}:* CIBIL score ({cibil_score}) is below minimum origination threshold of 650.")
elif actual_foir <= (max_foir_cap * 100):
    decision_status = "INSTANT PRE-SANCTION APPROVED"
    sanctioned_amt = requested_amount
    st.success(f"*{decision_status}:* {applicant_name} qualifies for ₹{requested_amount:,.0f} at {annual_roi}% p.a. for {tenure_months} months (FOIR {actual_foir:.1f}% ≤ {max_foir_cap*100:.0f}% limit).")
elif max_eligible_loan >= 25000:
    decision_status = "COUNTER-OFFER GENERATED (FOIR Adjusted)"
    sanctioned_amt = max_eligible_loan
    st.warning(f"*{decision_status}:* Requested ₹{requested_amount:,.0f} pushes FOIR to {actual_foir:.1f}%. System recommends counter-offer of *₹{max_eligible_loan:,.0f}* (EMI: ₹{available_emi_capacity:,.0f}/mo) to stay within the {max_foir_cap*100:.0f}% FOIR cap.")
else:
    decision_status = "DECLINE (Insufficient Repayment Capacity)"
    st.error(f"*{decision_status}:* Existing EMIs (₹{existing_emis:,.0f}/mo) already consume available FOIR capacity.")

# Downloadable Pre-Sanction / Credit Decision Memo
memo_text = f"""====================================================
RETAIL LOAN ORIGINATION - PRE-SANCTION DECISION MEMO
====================================================
Generated On   : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Applicant Name : {applicant_name} ({city})
Employment     : {employment_type}
Loan Product   : {loan_type}
CIBIL Score    : {cibil_score}

FINANCIAL & FOIR SUMMARY:
- Net Monthly Income   : INR {net_monthly_income:,.2f}
- Existing Monthly EMI : INR {existing_emis:,.2f}
- Policy FOIR Cap      : {max_foir_cap*100:.0f}%
- Requested Loan       : INR {requested_amount:,.2f} ({tenure_months} months @ {annual_roi}% p.a.)
- Post-Loan FOIR       : {actual_foir:.2f}%

FINAL DECISION : {decision_status}
Eligible Offer : INR {sanctioned_amt:,.2f} (Monthly EMI: INR {calculate_emi(sanctioned_amt, annual_roi, tenure_months):,.2f})
===================================================="""

st.download_button("📄 Download Pre-Sanction Decision Memo (.txt)", memo_text, f"{applicant_name.replace(' ', '_')}_Sanction_Memo.txt", "text/plain")

# Visual Repayment & Amortization Breakdown
active_principal = requested_amount if actual_foir <= (max_foir_cap * 100) else max_eligible_loan
active_emi = calculate_emi(active_principal, annual_roi, tenure_months)

if active_principal > 0 and cibil_score >= 650:
    st.subheader("📈 Principal vs. Interest Repayment Breakdown (First 12 Months)")
    schedule = []
    balance = active_principal
    monthly_rate = (annual_roi / 12) / 100
    for month in range(1, min(tenure_months + 1, 13)):
        interest_part = balance * monthly_rate
        principal_part = active_emi - interest_part
        balance = max(balance - principal_part, 0)
        schedule.append({
            "Month": f"M{month:02d}",
            "Opening Balance (₹)": round(balance + principal_part, 2),
            "EMI (₹)": round(active_emi, 2),
            "Principal (₹)": round(principal_part, 2),
            "Interest (₹)": round(interest_part, 2),
            "Closing Balance (₹)": round(balance, 2)
        })
    sched_df = pd.DataFrame(schedule)
    st.bar_chart(sched_df.set_index("Month")[["Principal (₹)", "Interest (₹)"]])
    st.dataframe(sched_df, use_container_width=True, hide_index=True)
