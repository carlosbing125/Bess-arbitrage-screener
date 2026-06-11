"""
C&I Battery Storage (BESS) Arbitrage Screener & Auto-Memo Generator
SMBC India — Sunrise Sector Coverage | Interview portfolio piece
"""
import streamlit as st
import plotly.graph_objects as go
from core.state_data import STATE_DEFAULTS
from core.arbitrage import compute_economics
from core.memo import generate_memo

# SMBC brand palette — dark greens and blues
SMBC_GREEN, SMBC_DARK_GREEN = "#006646", "#004831"
SMBC_BLUE, SMBC_LIGHT = "#002d62", "#7fd0a8"

st.set_page_config(page_title="C&I BESS Arbitrage Screener", page_icon="🔋",
                   layout="wide")
st.title("🔋 C&I BESS Arbitrage Screener & Auto-Memo Generator")
st.caption("Merchant storage economics across Indian states · "
           "charge off-peak, discharge on-peak · screen → memo in seconds")

# ============================ SIDEBAR ============================
sb = st.sidebar
sb.title("⚙️ Screening Inputs")

sb.header("1 · Target State & Policy")
state = sb.selectbox("Target State", list(STATE_DEFAULTS.keys()))
d = STATE_DEFAULTS[state]
p = {
    # Tariff inputs pre-populated from state defaults, analyst-overridable.
    "peak":      sb.number_input("Peak ToD Tariff (₹/kWh)", 4.0, 20.0, d["peak"], 0.05),
    "off_peak":  sb.number_input("Off-Peak ToD Tariff (₹/kWh)", 1.0, 12.0, d["off_peak"], 0.05),
    "surcharge": sb.number_input("Open Access Surcharges (₹/kWh)", 0.0, 6.0, d["surcharge"], 0.05),
}

sb.header("2 · BESS Technology & Cost")
p["capex"]      = sb.number_input("BESS Capex (USD/kWh)", 80.0, 400.0, 150.0, 5.0)
p["cycle_life"] = sb.number_input("Cycle Life (full cycles)", 2000, 12000, 6000, 500)
p["dod"]        = sb.slider("Depth of Discharge (%)", 60, 100, 90, 1) / 100
p["rte"]        = sb.slider("Round-Trip Efficiency (%)", 75, 95, 88, 1) / 100
p["fx"]         = sb.number_input("USD-INR", 70.0, 110.0, 84.0, 0.5)

# ======================= ARBITRAGE ENGINE ========================
e = compute_economics(p)

c1, c2, c3, c4 = st.columns(4)
c1.metric("LCOS", f"₹{e['lcos']:.2f}/kWh",
          help="Capex + lifetime O&M spread over lifetime DISCHARGED energy "
               "(cycles × DoD × RTE). The cost every cycled kWh must clear.")
c2.metric("Effective Charging Cost", f"₹{e['charge_cost']:.2f}/kWh",
          help="Off-peak tariff ÷ round-trip efficiency — you buy more "
               "energy than you sell.")
c3.metric("Net Arbitrage Spread", f"₹{e['spread']:.2f}/kWh",
          delta=f"{e['buffer_pct']:.0f}% margin over cost stack",
          delta_color="normal" if e["spread"] > 0 else "inverse")
c4.metric("Simple Merchant Payback",
          "n/a" if e["payback"] == float("inf") else f"{e['payback']:.1f} yrs")

# -------- Daily Profitability Waterfall --------
# Reads left to right: start from peak revenue, strip out each cost layer,
# land on the net spread — the committee sees exactly what eats the margin.
st.subheader(f"Daily Profitability Waterfall — {state} (₹/kWh cycled)")
fig = go.Figure(go.Waterfall(
    orientation="v",
    measure=["absolute", "relative", "relative", "relative", "total"],
    x=["Peak ToD Revenue", "Charging Cost (incl. RTE losses)",
       "Open Access Surcharges", "LCOS", "Net Arbitrage Spread"],
    y=[p["peak"], -e["charge_cost"], -p["surcharge"], -e["lcos"], None],
    text=[f"₹{p['peak']:.2f}", f"−₹{e['charge_cost']:.2f}",
          f"−₹{p['surcharge']:.2f}", f"−₹{e['lcos']:.2f}",
          f"₹{e['spread']:.2f}"],
    textposition="outside",
    connector={"line": {"color": "#9aa5b1", "dash": "dot"}},
    increasing={"marker": {"color": SMBC_GREEN}},
    decreasing={"marker": {"color": SMBC_BLUE}},
    totals={"marker": {"color": SMBC_DARK_GREEN if e["spread"] > 0 else "#8b1e3f"}},
))
fig.update_layout(height=480, yaxis_title="₹/kWh", showlegend=False,
                  plot_bgcolor="white",
                  yaxis=dict(gridcolor="#e6eae8", zerolinecolor="#9aa5b1"))
st.plotly_chart(fig, use_container_width=True)

# ==================== AUTO-CREDIT MEMO GENERATOR ====================
st.divider()
st.subheader("📄 Auto-Generated Credit Memo — Market Risk & Economics")
st.caption("Generated strictly from the inputs above. Copy-paste ready for "
           "the credit application.")

memo, tone = generate_memo(state, d["narrative"], p, e)
if tone == "success":
    st.success(memo, icon="✅")
elif tone == "warning":
    st.warning(memo, icon="⚠️")
else:
    st.error(memo, icon="🛑")
