import streamlit as st
import pandas as pd
import numpy as np
import io
import csv

# ─── Page config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Talent Intelligence Platform",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
  [data-testid="stSidebar"] { background: #0f172a; }
  [data-testid="stSidebar"] * { color: #e2e8f0 !important; }
  .metric-card {
      background: linear-gradient(135deg,#1e3a5f,#0f2744);
      border-radius:12px; padding:18px 22px; margin:6px 0;
      border-left:4px solid #3b82f6; color:#fff;
  }
  .metric-card h4 { margin:0 0 4px 0; font-size:0.8rem; color:#94a3b8; }
  .metric-card h2 { margin:0; font-size:1.6rem; font-weight:700; color:#60a5fa; }
  .confidence-HIGH  { background:#16a34a; color:#fff; padding:4px 12px; border-radius:20px; font-weight:700; }
  .confidence-MEDIUM{ background:#d97706; color:#fff; padding:4px 12px; border-radius:20px; font-weight:700; }
  .confidence-LOW   { background:#dc2626; color:#fff; padding:4px 12px; border-radius:20px; font-weight:700; }
  .pipeline-Healthy   { color:#16a34a; font-weight:700; }
  .pipeline-Moderate  { color:#d97706; font-weight:700; }
  .pipeline-Low       { color:#dc2626; font-weight:700; }
  .section-header {
      background:linear-gradient(90deg,#1e3a5f,#0f2744);
      color:#fff; padding:10px 18px; border-radius:8px;
      margin:16px 0 10px 0; font-size:1rem; font-weight:600;
  }
  .blue-badge {
      background:#2563eb; color:#fff; padding:3px 10px;
      border-radius:12px; font-size:0.75rem; font-weight:600;
  }
  .stButton>button { border-radius:8px; font-weight:600; }
  div[data-testid="column"] .stButton>button { width:100%; }
</style>
""", unsafe_allow_html=True)

# ─── Reference data ─────────────────────────────────────────────────────────
COUNTRIES = [
    "United States","United Kingdom","Germany","France","India","Canada",
    "Australia","Singapore","UAE","Brazil","Mexico","Netherlands","Sweden",
    "Switzerland","Japan","South Korea","China","Indonesia","Malaysia",
    "Thailand","Philippines","Vietnam","South Africa","Nigeria","Kenya",
    "Egypt","Saudi Arabia","Qatar","Bahrain","Kuwait","Oman","Jordan",
    "Pakistan","Bangladesh","Sri Lanka","New Zealand","Ireland","Belgium",
    "Denmark","Norway","Finland","Austria","Italy","Spain","Portugal",
    "Poland","Czech Republic","Hungary","Romania","Turkey","Argentina",
    "Chile","Colombia","Peru","Venezuela","Israel","Ukraine","Russia",
    "Hong Kong","Taiwan","Myanmar","Cambodia","Nepal","Ethiopia","Ghana",
]

JOB_FAMILIES = {
    "Engineering & Technology": [
        "Software Engineer","Data Engineer","DevOps Engineer","Cloud Architect",
        "Machine Learning Engineer","QA Engineer","Embedded Systems Engineer",
        "Network Engineer","Security Engineer","Frontend Developer",
    ],
    "Finance & Accounting": [
        "Financial Analyst","Accountant","Auditor","Risk Manager",
        "Investment Banker","Treasury Analyst","Tax Specialist",
    ],
    "Sales & Business Development": [
        "Sales Executive","Account Manager","Business Development Manager",
        "Pre-Sales Consultant","Inside Sales Representative",
    ],
    "Human Resources": [
        "HR Business Partner","Recruiter","Talent Acquisition Specialist",
        "Compensation Analyst","L&D Manager","HRIS Analyst",
    ],
    "Marketing": [
        "Digital Marketing Manager","Brand Manager","Content Strategist",
        "SEO Specialist","Growth Hacker","Product Marketing Manager",
    ],
    "Operations & Supply Chain": [
        "Operations Manager","Supply Chain Analyst","Logistics Coordinator",
        "Procurement Manager","Warehouse Manager",
    ],
    "Healthcare": [
        "Nurse","Doctor","Medical Technician","Pharmacist",
        "Healthcare Administrator","Radiologist",
    ],
    "Legal & Compliance": [
        "Corporate Lawyer","Compliance Officer","Paralegal","Contract Manager",
    ],
    "Product & Design": [
        "Product Manager","UX Designer","UI Designer","Product Designer",
        "Scrum Master","Product Owner",
    ],
}

BLUE_COLLAR_ROLES = {
    "High Visibility": [
        "Registered Nurse","Licensed Practical Nurse","Medical Technician",
        "Electrician","Plumber","HVAC Technician","Automotive Technician",
        "Truck Driver","Bus Driver","Delivery Driver","Forklift Operator",
    ],
    "Medium Visibility": [
        "Sales Executive","Retail Associate","Customer Service Rep",
        "Security Guard","Cook / Chef","Machine Operator",
        "Warehouse Associate","Packaging Worker","Quality Inspector",
        "Welder","Carpenter","Mason",
    ],
    "Low Visibility": [
        "Construction Worker","General Helper / Laborer",
        "Janitor / Cleaner","Farm Worker / Agricultural Laborer",
        "Garbage Collector","Domestic Worker","Street Vendor",
        "Sewage Worker","Quarry Worker","Mining Laborer",
    ],
}

# Blue-collar country multipliers (Low/Med/High/Max)
COUNTRY_MULTIPLIERS = {
    "United States":    (3.2, 5.1, 8.4, 14.2),
    "United Kingdom":   (2.8, 4.6, 7.2, 12.1),
    "Germany":          (2.5, 4.1, 6.8, 11.5),
    "France":           (2.6, 4.3, 7.0, 11.8),
    "India":            (4.5, 7.8, 13.2, 22.4),
    "Canada":           (3.0, 4.8, 7.8, 13.0),
    "Australia":        (2.9, 4.7, 7.5, 12.5),
    "Singapore":        (2.2, 3.6, 5.8, 9.4),
    "UAE":              (3.8, 6.2, 10.1, 17.2),
    "Brazil":           (4.1, 6.9, 11.4, 19.3),
    "Mexico":           (4.0, 6.7, 11.0, 18.7),
    "Netherlands":      (2.4, 3.9, 6.3, 10.6),
    "Sweden":           (2.3, 3.7, 6.0, 10.1),
    "Switzerland":      (2.1, 3.5, 5.6, 9.2),
    "Japan":            (2.6, 4.2, 6.9, 11.6),
    "South Korea":      (2.7, 4.4, 7.1, 11.9),
    "China":            (4.8, 8.2, 13.9, 23.6),
    "Indonesia":        (4.6, 7.9, 13.4, 22.8),
    "Malaysia":         (3.5, 5.8, 9.4, 16.0),
    "Thailand":         (3.6, 6.0, 9.8, 16.6),
    "Philippines":      (4.0, 6.7, 11.0, 18.7),
    "Vietnam":          (4.2, 7.1, 11.7, 19.9),
    "South Africa":     (3.9, 6.5, 10.6, 18.0),
    "Nigeria":          (4.4, 7.5, 12.5, 21.2),
    "Kenya":            (4.3, 7.3, 12.1, 20.5),
    "Egypt":            (4.1, 6.9, 11.4, 19.3),
    "Saudi Arabia":     (3.7, 6.1, 9.9, 16.8),
    "Qatar":            (3.5, 5.8, 9.4, 16.0),
    "Bahrain":          (3.4, 5.6, 9.1, 15.4),
    "Kuwait":           (3.6, 5.9, 9.6, 16.3),
    "Oman":             (3.5, 5.7, 9.3, 15.8),
    "Jordan":           (3.8, 6.3, 10.2, 17.3),
    "Pakistan":         (4.3, 7.3, 12.1, 20.5),
    "Bangladesh":       (4.5, 7.6, 12.8, 21.7),
    "Sri Lanka":        (3.8, 6.4, 10.4, 17.6),
    "New Zealand":      (2.8, 4.5, 7.3, 12.3),
    "Ireland":          (2.5, 4.1, 6.7, 11.3),
    "Belgium":          (2.4, 4.0, 6.5, 10.9),
    "Denmark":          (2.3, 3.8, 6.1, 10.3),
    "Norway":           (2.2, 3.6, 5.9, 9.9),
    "Finland":          (2.3, 3.7, 6.0, 10.1),
    "Austria":          (2.4, 4.0, 6.4, 10.8),
    "Italy":            (2.7, 4.4, 7.1, 11.9),
    "Spain":            (2.8, 4.5, 7.3, 12.3),
    "Portugal":         (2.6, 4.3, 7.0, 11.8),
    "Poland":           (3.0, 4.9, 7.9, 13.4),
    "Czech Republic":   (2.9, 4.7, 7.6, 12.8),
    "Hungary":          (3.0, 4.9, 8.0, 13.5),
    "Romania":          (3.2, 5.2, 8.5, 14.4),
    "Turkey":           (3.5, 5.8, 9.4, 16.0),
    "Argentina":        (3.8, 6.4, 10.4, 17.6),
    "Chile":            (3.6, 6.0, 9.8, 16.6),
    "Colombia":         (3.9, 6.5, 10.6, 18.0),
    "Peru":             (3.8, 6.4, 10.4, 17.6),
    "Israel":           (2.6, 4.3, 7.0, 11.8),
    "Hong Kong":        (2.3, 3.8, 6.1, 10.3),
    "Taiwan":           (2.7, 4.4, 7.1, 11.9),
}

def get_multiplier(country, visibility):
    base = COUNTRY_MULTIPLIERS.get(country, (3.5, 5.8, 9.5, 16.0))
    if visibility == "High Visibility":
        return base[0], base[1]
    elif visibility == "Medium Visibility":
        return base[1], base[2]
    else:
        return base[2], base[3]

# ─── Non-blue-collar calculation ────────────────────────────────────────────
def get_reach_factor(profile_count, posting_count):
    if posting_count == 0:
        return 0.06
    ratio = profile_count / posting_count
    if ratio >= 0.30: return 0.35
    if ratio >= 0.15: return 0.25
    if ratio >= 0.08: return 0.15
    if ratio >= 0.03: return 0.10
    return 0.06

def get_fill_multiplier(days_to_fill):
    if days_to_fill < 20: return 6.0
    if days_to_fill < 30: return 4.0
    if days_to_fill < 45: return 2.5
    if days_to_fill < 60: return 1.8
    if days_to_fill < 90: return 1.3
    return 1.0

def calc_non_blue_collar(profile_count, posting_count, days_to_fill):
    reach = get_reach_factor(profile_count, posting_count)
    signal_a = profile_count / reach if reach else 0
    fill_mult = get_fill_multiplier(days_to_fill)
    signal_b = posting_count * fill_mult
    final = (signal_a * 0.60) + (signal_b * 0.40)
    ratio = signal_a / signal_b if signal_b else 999
    if ratio <= 1.3: conf = "HIGH"
    elif ratio <= 2.0: conf = "MEDIUM"
    else: conf = "LOW"
    pipeline_pct = (profile_count / final * 100) if final else 0
    if pipeline_pct >= 25: pipeline = "Healthy"
    elif pipeline_pct >= 10: pipeline = "Moderate"
    else: pipeline = "Low"
    return {
        "signal_a": round(signal_a),
        "signal_b": round(signal_b),
        "final_pool": round(final),
        "reach_factor": reach,
        "fill_multiplier": fill_mult,
        "confidence": conf,
        "pipeline_pct": round(pipeline_pct, 1),
        "pipeline_status": pipeline,
    }

# ─── Blue-collar calculation ─────────────────────────────────────────────────
def calc_blue_collar(occ_base, penetration_pct, visibility, country):
    penetration = penetration_pct / 100
    low_m, high_m = get_multiplier(country, visibility)
    med_m = (low_m + high_m) / 2
    max_m = high_m * 1.3
    conservative = round(occ_base * penetration * low_m)
    realistic    = round(occ_base * penetration * med_m)
    aggressive   = round(occ_base * penetration * high_m)
    extreme      = round(occ_base * penetration * max_m)
    return {
        "conservative": conservative,
        "realistic":    realistic,
        "aggressive":   aggressive,
        "extreme":      extreme,
        "multipliers":  (round(low_m,2), round(med_m,2), round(high_m,2), round(max_m,2)),
    }

# ─── CSV export helper ───────────────────────────────────────────────────────
def to_csv(rows, headers):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(headers)
    w.writerows(rows)
    return buf.getvalue().encode()

# ═══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🧠 Talent Intelligence")
    st.markdown("---")

    mode = st.radio(
        "Select Mode",
        ["📊 Non-Blue Collar", "🔵 Blue Collar"],
        index=0,
    )

    is_blue = mode.startswith("🔵")

    st.markdown("---")
    st.markdown("### 🌍 Country")
    selected_country = st.selectbox("Country", COUNTRIES, index=0, label_visibility="collapsed")

    st.markdown("---")
    if is_blue:
        st.markdown("### Role Selection")
        visibility = st.selectbox("Visibility Tier", list(BLUE_COLLAR_ROLES.keys()))
        role = st.selectbox("Role", BLUE_COLLAR_ROLES[visibility])
    else:
        st.markdown("### Role Selection")
        job_family = st.selectbox("Job Family", list(JOB_FAMILIES.keys()))
        role = st.selectbox("Occupation", JOB_FAMILIES[job_family])

    st.markdown("---")
    st.markdown(
        '<span class="blue-badge">🔵 Blue Collar</span>' if is_blue else
        '<span style="background:#7c3aed;color:#fff;padding:3px 10px;border-radius:12px;font-size:0.75rem;font-weight:600;">⚪ Non-Blue Collar</span>',
        unsafe_allow_html=True
    )

# ═══════════════════════════════════════════════════════════════════════════════
#  HEADER
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown(f"""
<div style="background:linear-gradient(135deg,#0f2744,#1e3a5f);
            border-radius:14px;padding:24px 30px;margin-bottom:20px;">
  <h1 style="color:#60a5fa;margin:0;font-size:1.8rem;">🧠 Talent Intelligence Platform</h1>
  <p style="color:#94a3b8;margin:6px 0 0 0;font-size:0.95rem;">
    {'🔵 Blue Collar Mode' if is_blue else '⚪ Non-Blue Collar Mode'} &nbsp;|&nbsp;
    {selected_country} &nbsp;|&nbsp; {role}
  </p>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  TABS
# ═══════════════════════════════════════════════════════════════════════════════
if is_blue:
    tab_calc, tab_bulk, tab_insights = st.tabs(["⚙️ Calculator", "📋 Bulk Upload", "📈 Insights"])
else:
    tab_calc, tab_bulk, tab_insights = st.tabs(["⚙️ Calculator", "📋 Bulk Upload", "📈 Insights"])

# ─────────────────────────────────────────────────────────────────────────────
# TAB 1 — CALCULATOR
# ─────────────────────────────────────────────────────────────────────────────
with tab_calc:
    if is_blue:
        # ── Blue Collar Inputs ──
        st.markdown('<div class="section-header">🔵 Blue Collar Talent Pool Estimator</div>', unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)
        with col1:
            occ_base = st.number_input("OCC Base (Occupation Base Size)", min_value=100, value=50000, step=1000)
        with col2:
            penetration = st.number_input("Market Penetration (%)", min_value=0.1, max_value=100.0, value=5.0, step=0.5)
        with col3:
            st.markdown(f"**Visibility Tier**")
            st.info(visibility)

        if st.button("▶ Calculate Blue Collar Pool", type="primary"):
            res = calc_blue_collar(occ_base, penetration, visibility, selected_country)
            mults = res["multipliers"]

            st.markdown('<div class="section-header">📊 Scenario Results</div>', unsafe_allow_html=True)
            c1,c2,c3,c4 = st.columns(4)
            scenarios = [
                ("Conservative (Low)",   res["conservative"], mults[0], "#64748b"),
                ("Realistic (Medium)",   res["realistic"],    mults[1], "#3b82f6"),
                ("Aggressive (High)",    res["aggressive"],   mults[2], "#10b981"),
                ("Extreme (Max)",        res["extreme"],      mults[3], "#f59e0b"),
            ]
            for col, (label, val, mult, color) in zip([c1,c2,c3,c4], scenarios):
                with col:
                    st.markdown(f"""
                    <div class="metric-card" style="border-left:4px solid {color}">
                      <h4>{label}</h4>
                      <h2 style="color:{color}">{val:,}</h2>
                      <small style="color:#94a3b8">Multiplier: {mult}×</small>
                    </div>""", unsafe_allow_html=True)

            st.markdown("---")
            col_l, col_r = st.columns(2)
            with col_l:
                st.markdown("**Multiplier Framework Used:**")
                mdf = pd.DataFrame({
                    "Scenario": ["Conservative","Realistic","Aggressive","Extreme"],
                    "Multiplier": list(mults),
                    "Est. Talent Pool": [res["conservative"],res["realistic"],res["aggressive"],res["extreme"]]
                })
                st.dataframe(mdf, use_container_width=True, hide_index=True)
            with col_r:
                st.markdown("**Input Summary:**")
                st.json({
                    "Country": selected_country,
                    "Role": role,
                    "OCC Base": f"{occ_base:,}",
                    "Penetration": f"{penetration}%",
                    "Visibility": visibility,
                })

            # Download
            rows = [(selected_country, role, visibility, occ_base, penetration,
                     res["conservative"], res["realistic"], res["aggressive"], res["extreme"])]
            csv_data = to_csv(rows, ["Country","Role","Visibility","OCC Base","Penetration%",
                                     "Conservative","Realistic","Aggressive","Extreme"])
            st.download_button("⬇ Download Results (CSV)", csv_data, "blue_collar_results.csv","text/csv")

    else:
        # ── Non-Blue Collar Inputs ──
        st.markdown('<div class="section-header">⚪ Non-Blue Collar Talent Pool Estimator</div>', unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)
        with col1:
            profile_count = st.number_input("Profile Dump Count (Supply)", min_value=0, value=5000, step=100)
        with col2:
            posting_count = st.number_input("Job Postings Count (Demand)", min_value=0, value=800, step=10)
        with col3:
            days_to_fill = st.number_input("Avg Days to Fill", min_value=1, max_value=365, value=35)

        if st.button("▶ Calculate Talent Pool", type="primary"):
            res = calc_non_blue_collar(profile_count, posting_count, days_to_fill)

            st.markdown('<div class="section-header">📊 Results</div>', unsafe_allow_html=True)
            c1,c2,c3,c4 = st.columns(4)
            with c1:
                st.markdown(f"""<div class="metric-card">
                  <h4>Signal A (Profile-Based)</h4><h2>{res['signal_a']:,}</h2>
                  <small>Reach: {res['reach_factor']*100:.0f}% | Weight: 60%</small></div>""",
                  unsafe_allow_html=True)
            with c2:
                st.markdown(f"""<div class="metric-card">
                  <h4>Signal B (Posting-Based)</h4><h2>{res['signal_b']:,}</h2>
                  <small>Fill mult: {res['fill_multiplier']}× | Weight: 40%</small></div>""",
                  unsafe_allow_html=True)
            with c3:
                st.markdown(f"""<div class="metric-card" style="border-left:4px solid #10b981">
                  <h4>Final Talent Pool</h4><h2 style="color:#34d399">{res['final_pool']:,}</h2>
                  <small>(60% A + 40% B)</small></div>""", unsafe_allow_html=True)
            with c4:
                conf = res['confidence']
                badge_color = {"HIGH":"#16a34a","MEDIUM":"#d97706","LOW":"#dc2626"}.get(conf,"#64748b")
                st.markdown(f"""<div class="metric-card" style="border-left:4px solid {badge_color}">
                  <h4>Confidence Level</h4>
                  <h2 style="color:{badge_color}">{conf}</h2>
                  <small>Pipeline: {res['pipeline_pct']}% ({res['pipeline_status']})</small></div>""",
                  unsafe_allow_html=True)

            st.markdown("---")
            col_l, col_r = st.columns(2)
            with col_l:
                st.markdown("**Signal Breakdown:**")
                sdf = pd.DataFrame({
                    "Signal": ["A – Profile Dump","B – Job Postings","Final (60/40 blend)"],
                    "Value": [f"{res['signal_a']:,}", f"{res['signal_b']:,}", f"{res['final_pool']:,}"],
                    "Weight": ["60%","40%","–"],
                })
                st.dataframe(sdf, use_container_width=True, hide_index=True)
            with col_r:
                p = res['pipeline_pct']
                p_color = "#16a34a" if p>=25 else ("#d97706" if p>=10 else "#dc2626")
                st.markdown("**Pipeline Coverage Benchmark:**")
                st.markdown(f"""
                <div style="background:#0f172a;padding:16px;border-radius:10px;">
                  <div style="display:flex;justify-content:space-between;margin-bottom:8px;">
                    <span style="color:#94a3b8">Coverage</span>
                    <span style="color:{p_color};font-weight:700">{p}% — {res['pipeline_status']}</span>
                  </div>
                  <div style="background:#1e293b;border-radius:6px;height:12px;">
                    <div style="background:{p_color};width:{min(p,100)}%;height:12px;border-radius:6px;"></div>
                  </div>
                  <div style="margin-top:8px;font-size:0.78rem;color:#64748b">
                    ≥25% Healthy | 10–24% Moderate | &lt;10% Low
                  </div>
                </div>""", unsafe_allow_html=True)

            rows = [(selected_country, role, profile_count, posting_count, days_to_fill,
                     res['signal_a'], res['signal_b'], res['final_pool'],
                     res['confidence'], res['pipeline_pct'], res['pipeline_status'])]
            csv_data = to_csv(rows, ["Country","Role","Profiles","Postings","Days to Fill",
                                     "Signal A","Signal B","Final Pool","Confidence","Pipeline %","Pipeline Status"])
            st.download_button("⬇ Download Results (CSV)", csv_data, "talent_pool_results.csv","text/csv")

# ─────────────────────────────────────────────────────────────────────────────
# TAB 2 — BULK UPLOAD
# ─────────────────────────────────────────────────────────────────────────────
with tab_bulk:
    st.markdown('<div class="section-header">📋 Bulk Processing</div>', unsafe_allow_html=True)

    if is_blue:
        st.markdown("**Required columns:** `Country, Role, Visibility, OCC_Base, Penetration_Pct`")
        template_rows = [
            ["United States","Electrician","High Visibility",50000,5.0],
            ["India","Construction Worker","Low Visibility",120000,3.5],
        ]
        template_csv = to_csv(template_rows, ["Country","Role","Visibility","OCC_Base","Penetration_Pct"])
        st.download_button("⬇ Download Template", template_csv, "blue_collar_template.csv","text/csv")
        uploaded = st.file_uploader("Upload CSV", type=["csv"])
        if uploaded:
            df = pd.read_csv(uploaded)
            results = []
            for _, row in df.iterrows():
                r = calc_blue_collar(row["OCC_Base"], row["Penetration_Pct"],
                                     row["Visibility"], row["Country"])
                results.append([row["Country"], row["Role"], row["Visibility"],
                                 r["conservative"],r["realistic"],r["aggressive"],r["extreme"]])
            rdf = pd.DataFrame(results, columns=["Country","Role","Visibility",
                                                  "Conservative","Realistic","Aggressive","Extreme"])
            st.dataframe(rdf, use_container_width=True, hide_index=True)
            out_csv = rdf.to_csv(index=False).encode()
            st.download_button("⬇ Download Results", out_csv, "bulk_blue_collar_results.csv","text/csv")
    else:
        st.markdown("**Required columns:** `Country, Role, Profile_Count, Posting_Count, Days_to_Fill`")
        template_rows = [
            ["United States","Software Engineer",8000,1200,28],
            ["India","Data Engineer",12000,900,35],
        ]
        template_csv = to_csv(template_rows, ["Country","Role","Profile_Count","Posting_Count","Days_to_Fill"])
        st.download_button("⬇ Download Template", template_csv, "non_blue_collar_template.csv","text/csv")
        uploaded = st.file_uploader("Upload CSV", type=["csv"])
        if uploaded:
            df = pd.read_csv(uploaded)
            results = []
            for _, row in df.iterrows():
                r = calc_non_blue_collar(row["Profile_Count"], row["Posting_Count"], row["Days_to_Fill"])
                results.append([row["Country"], row["Role"], r["signal_a"], r["signal_b"],
                                 r["final_pool"], r["confidence"], r["pipeline_pct"], r["pipeline_status"]])
            rdf = pd.DataFrame(results, columns=["Country","Role","Signal A","Signal B",
                                                  "Final Pool","Confidence","Pipeline %","Status"])
            st.dataframe(rdf, use_container_width=True, hide_index=True)
            out_csv = rdf.to_csv(index=False).encode()
            st.download_button("⬇ Download Results", out_csv, "bulk_non_blue_collar_results.csv","text/csv")

# ─────────────────────────────────────────────────────────────────────────────
# TAB 3 — INSIGHTS
# ─────────────────────────────────────────────────────────────────────────────
with tab_insights:
    st.markdown('<div class="section-header">📈 Country Insights & Reference Data</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([2,1])
    with col1:
        st.markdown("**Available Countries in Platform**")
        country_df = pd.DataFrame({
            "Country": list(COUNTRY_MULTIPLIERS.keys()),
            "Low Multiplier":  [v[0] for v in COUNTRY_MULTIPLIERS.values()],
            "Med Multiplier":  [v[1] for v in COUNTRY_MULTIPLIERS.values()],
            "High Multiplier": [v[2] for v in COUNTRY_MULTIPLIERS.values()],
            "Max Multiplier":  [v[3] for v in COUNTRY_MULTIPLIERS.values()],
        })
        st.dataframe(country_df, use_container_width=True, hide_index=True, height=400)

    with col2:
        st.markdown("**Methodology Quick Reference**")
        if is_blue:
            st.markdown("""
**Blue Collar Formula:**
> Talent = OCC Base × Penetration × Multiplier

**Visibility → Multiplier Mapping:**
- 🟢 High Visibility → Low–Med multipliers
- 🟡 Medium Visibility → Med–High multipliers
- 🔴 Low Visibility → High–Max multipliers

**4 Scenarios:**
- Conservative (Low)
- Realistic (Medium)
- Aggressive (High)
- Extreme (Max)
""")
        else:
            st.markdown("""
**Non-Blue Collar Formula:**
> Signal A = Profiles ÷ Sourcing Reach
> Signal B = Postings × Fill Rate Mult
> **Final = (A × 60%) + (B × 40%)**

**Confidence:**
- 🟢 HIGH: ratio ≤ 1.3
- 🟡 MEDIUM: ratio ≤ 2.0
- 🔴 LOW: ratio > 2.0

**Pipeline Benchmark:**
- ≥25% → Healthy
- 10–24% → Moderate
- <10% → Low
""")

    st.markdown("---")
    st.markdown("**Blue Collar Role Classification**")
    bcdf_rows = []
    for vis, roles in BLUE_COLLAR_ROLES.items():
        for r in roles:
            bcdf_rows.append({"Visibility": vis, "Role": r})
    bcdf = pd.DataFrame(bcdf_rows)
    st.dataframe(bcdf, use_container_width=True, hide_index=True, height=300)

# ─── Footer ──────────────────────────────────────────────────────────────────
st.markdown("""
<hr style="border:1px solid #1e3a5f;margin-top:30px">
<div style="text-align:center;color:#475569;font-size:0.8rem;padding:10px">
  🧠 Talent Intelligence Platform &nbsp;|&nbsp; Powered by Draup Methodology
</div>
""", unsafe_allow_html=True)
