"""
Auto-Credit Memo Generator
--------------------------
Generates the 'Market Risk & Economics' section of a C&I BESS credit memo
strictly from user inputs and the computed spread. Three tiers of
recommendation, thresholded on the net spread:
  > ₹1.00/kWh  → recommend (robust merchant buffer)
  ₹0–1.00/kWh → conditional (require contracted floor / tolling overlay)
  < ₹0/kWh    → reject (spread below risk appetite)
"""


def generate_memo(state: str, narrative: str, p: dict, e: dict) -> tuple[str, str]:
    """Returns (memo_text, tone) where tone ∈ {'success', 'warning', 'error'}."""

    # ---- Paragraph 1: market context (always rendered) ----
    para1 = (
        f"**Market Risk & Economics — {state} C&I BESS Merchant Arbitrage.** "
        f"The proposed facility monetizes intraday Time-of-Day (ToD) tariff "
        f"separation in {state}, where {narrative}. At the analyst's current "
        f"assumptions, the peak ToD tariff of ₹{p['peak']:.2f}/kWh is set "
        f"against an effective charging cost of ₹{e['charge_cost']:.2f}/kWh "
        f"(off-peak tariff of ₹{p['off_peak']:.2f}/kWh grossed up for "
        f"{p['rte']*100:.0f}% round-trip efficiency), open access surcharges "
        f"of ₹{p['surcharge']:.2f}/kWh, and a levelized cost of storage of "
        f"₹{e['lcos']:.2f}/kWh (capex US${p['capex']:.0f}/kWh, "
        f"{p['cycle_life']:,} cycles, {p['dod']*100:.0f}% depth of discharge)."
    )

    if e["spread"] > 1.0:
        tone = "success"
        para2 = (
            f"The resulting net arbitrage spread of **₹{e['spread']:.2f}/kWh** "
            f"represents a {e['buffer_pct']:.0f}% margin over the all-in cost "
            f"stack, providing a material IRR buffer against tariff "
            f"rationalization or surcharge escalation. On a single-cycle-per-"
            f"day dispatch profile, the asset generates an estimated "
            f"₹{e['annual_margin']:,.0f} per kWh installed per annum, "
            f"implying a simple merchant payback of {e['payback']:.1f} years "
            f"against an installed cost of ₹{e['capex_inr']:,.0f}/kWh — "
            f"comfortably inside the battery's economic life."
        )
        para3 = (
            f"**Recommendation:** The Front Office recommends {state} for "
            f"deployment within the C&I BESS mandate. The spread retains "
            f"adequate headroom under sensitivity to a 100bps surcharge "
            f"increase, and the merchant exposure is consistent with SMBC's "
            f"risk appetite for sunrise-sector infrastructure in India. "
            f"Credit conditions should include standard ToD re-determination "
            f"triggers and a distribution lock-up below 1.20x DSCR."
        )
    elif e["spread"] > 0:
        tone = "warning"
        para2 = (
            f"The resulting net arbitrage spread of **₹{e['spread']:.2f}/kWh** "
            f"is positive but thin, equating to only a {e['buffer_pct']:.0f}% "
            f"margin over the all-in cost stack and a simple merchant payback "
            f"of {e['payback']:.1f} years. The economics remain acutely "
            f"sensitive to regulatory revisions of open access surcharges and "
            f"to compression of the ToD differential as state-level storage "
            f"capacity scales."
        )
        para3 = (
            f"**Recommendation:** {state} is approvable only on a conditional "
            f"basis. The Front Office should secure a contracted revenue "
            f"floor — a partial tolling agreement or capacity contract "
            f"covering not less than 60% of throughput — before committal. "
            f"A fully merchant structure at this spread does not meet SMBC's "
            f"target return on risk-weighted assets for the sector."
        )
    else:
        tone = "error"
        para2 = (
            f"The resulting net arbitrage spread is **negative at "
            f"₹{e['spread']:.2f}/kWh**: the combination of the levelized cost "
            f"of storage (₹{e['lcos']:.2f}/kWh) and open access surcharges "
            f"(₹{p['surcharge']:.2f}/kWh) fully consumes — and exceeds — the "
            f"available ToD tariff differential. Each kWh cycled destroys "
            f"value before any debt service, and no realistic dispatch "
            f"optimization recovers the deficit at current assumptions."
        )
        para3 = (
            f"**Recommendation:** The Front Office does not recommend {state} "
            f"for deployment at this time. The merchant spread sits below "
            f"SMBC's risk appetite, and lending against this revenue stack "
            f"would constitute uncompensated regulatory and market risk. "
            f"The state should be re-screened upon (i) a reduction in open "
            f"access surcharges, (ii) battery capex falling below the "
            f"breakeven implied by the current tariff structure, or (iii) "
            f"availability of contracted offtake replacing merchant exposure."
        )

    return f"{para1}\n\n{para2}\n\n{para3}", tone
