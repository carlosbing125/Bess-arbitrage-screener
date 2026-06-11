"""
Illustrative state-level Time-of-Day (ToD) tariff and open access defaults
for C&I consumers. These pre-populate the sidebar when a state is selected
and remain fully overridable by the analyst — the screener is assumption-
driven, not a tariff database.
"""

STATE_DEFAULTS = {
    "Gujarat": {
        "peak": 8.90, "off_peak": 4.10, "surcharge": 1.40,
        "narrative": ("deep solar penetration depresses midday clearing prices "
                      "while industrial evening demand sustains a firm peak block"),
    },
    "Maharashtra": {
        "peak": 10.20, "off_peak": 4.90, "surcharge": 2.60,
        "narrative": ("headline ToD spreads are wide, but cross-subsidy and "
                      "additional surcharges on open access consumption are "
                      "among the highest in India"),
    },
    "Karnataka": {
        "peak": 8.20, "off_peak": 4.40, "surcharge": 1.10,
        "narrative": ("a supportive open access regime and high renewable share "
                      "create reliable intraday price separation"),
    },
    "Tamil Nadu": {
        "peak": 9.00, "off_peak": 4.50, "surcharge": 1.90,
        "narrative": ("strong wind seasonality drives volatile off-peak pricing, "
                      "with discom financial stress a persistent counterparty theme"),
    },
}
