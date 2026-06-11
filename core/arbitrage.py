"""
The Arbitrage Engine
--------------------
Two calculations underpin the screen:

1. LCOS (Levelized Cost of Storage, ₹/kWh discharged):
   The all-in cost of pushing one usable kWh through the battery over its
   life. We spread (capex + lifetime O&M) over total lifetime DISCHARGED
   energy. Throughput per kWh installed = cycle life × DoD × round-trip
   efficiency — i.e. you only get paid for what comes OUT of the battery.

2. Net Arbitrage Spread (₹/kWh):
   Peak ToD tariff
   − effective charging cost (off-peak tariff grossed up for RTE losses:
     you must buy 1/RTE kWh to sell 1 kWh)
   − open access surcharges (levied on the discharged/wheeled energy)
   − LCOS
   A positive spread means every cycled kWh covers its full lifecycle cost
   AND contributes margin — the merchant equity story holds.
"""

OM_UPLIFT = 0.15   # lifetime O&M + augmentation, as a fraction of capex
CYCLES_PER_DAY = 1  # standard C&I arbitrage: one charge/discharge cycle daily


def lcos_inr_per_kwh(capex_usd_kwh: float, fx: float, cycle_life: int,
                     dod: float, rte: float) -> float:
    """Lifecycle cost per kWh DISCHARGED (₹/kWh)."""
    capex_inr = capex_usd_kwh * fx                      # ₹ per kWh installed
    lifetime_cost = capex_inr * (1 + OM_UPLIFT)         # capex + O&M
    lifetime_throughput = cycle_life * dod * rte        # usable kWh out, per kWh installed
    return lifetime_cost / lifetime_throughput


def compute_economics(p: dict) -> dict:
    """Full per-kWh economics stack for the selected state and assumptions."""
    lcos = lcos_inr_per_kwh(p["capex"], p["fx"], p["cycle_life"],
                            p["dod"], p["rte"])
    # Charging cost grossed up for round-trip losses: buy 1/RTE to deliver 1.
    charge_cost = p["off_peak"] / p["rte"]
    spread = p["peak"] - (charge_cost + p["surcharge"] + lcos)

    # Annual margin per kWh installed: spread × usable energy cycled per year.
    annual_margin = spread * p["dod"] * CYCLES_PER_DAY * 365
    capex_inr = p["capex"] * p["fx"]
    # Simple payback on the merchant margin — a quick IRR proxy for screening.
    payback = capex_inr / annual_margin if annual_margin > 0 else float("inf")

    return {
        "lcos": lcos,
        "charge_cost": charge_cost,
        "spread": spread,
        "annual_margin": annual_margin,
        "capex_inr": capex_inr,
        "payback": payback,
        # Margin as % of total cost stack — the buffer before the trade
        # goes underwater if tariffs or surcharges move against us.
        "buffer_pct": spread / (charge_cost + p["surcharge"] + lcos) * 100,
    }
