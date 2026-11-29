"""Inputs for the Chokepoint Integrated Risk Model (CIRM).

Every uncertain input is a distribution:
  ("tri", low, mode, high)   triangular
  ("uni", low, high)         uniform
  ("logu", low, high)        log-uniform (for quantities spread over orders of magnitude)
  ("const", value)
Sources are given beside each value with their Admiralty grade where one exists in the
project's provenance files; "est." marks a judgement-based estimate.
"""

import network as _net

def _lane_days(closed, lane):
    """Extra days at sea on a trade lane when a chokepoint closes, from the network model (14 knots),
    with +/-15% for ship speed and routing."""
    d = [r["extra_days"] for r in _net.reroute(closed) if r["lane"] == lane][0]
    return ("tri", 0.85 * d, d, 1.15 * d)

SUEZ_DAYS = _lane_days(("Suez",), "Shanghai-Rotterdam")          # about 9.9 days
MALACCA_DAYS = _lane_days(("Malacca",), "Shanghai-Rotterdam")    # about 3.5 days via Lombok/Sunda

# ---------------------------------------------------------------- global behaviour
GLOBAL = {
    # value of a statistical life, US$ million (OECD and US agencies use roughly 1-10m)
    "vsl": ("logu", 1.0, 10.0),
    # LNG: short-run price response and the deadweight share of extra LNG spending (est.)
    "eps_g": ("tri", 0.2, 0.3, 0.5), "dw": ("uni", 0.2, 0.5),
    "lng_trade": ("tri", 0.15, 0.19, 0.25),   # world LNG trade, US$ tn a year (est. 2024-26)
    # short-run price elasticity of oil demand (absolute value): Hamilton (2009) meta -0.05 to -0.07;
    # recent estimates -0.12 to -0.35 (Baumeister and Hamilton 2019; Balke et al. 2024)
    "eps_d": ("tri", 0.05, 0.12, 0.35),
    # short-run supply elasticity outside the chokepoint: 0.08-0.15 (Baumeister and Hamilton; Caldara et al.)
    "eps_s": ("tri", 0.05, 0.10, 0.15),
    # % of world GDP lost per 1% oil-price rise sustained for a year: IMF rule of thumb,
    # 10% for a year -> output -0.1% to -0.2% (IMF, March 2026); EBRD ~0.1
    "eta": ("uni", 0.010, 0.020),
    # cost of one extra day in transit, share of cargo value. Hummels and Schaur (2013): 0.6-2.1%/day for
    # time-sensitive manufactures; bulk and oil far lower, so a blended value is used (est.)
    "c_day": ("tri", 0.0010, 0.0030, 0.0080),
    # freight cost as a share of cargo value (est., 2-6% for containers, 2-5% for oil)
    "freight_share": ("uni", 0.02, 0.06),
    "oil_freight_share": ("uni", 0.02, 0.05),
}

# ---------------------------------------------------------------- periods
# Units: GDP and trade values in US$ trillion (current), oil in million barrels a day (mb/d),
# prices in US$/barrel, hull values in US$ million, durations as a share of a year.
PERIODS = {
    "hormuz_1987": dict(
        label="Hormuz: Tanker War (peak 1987)", lng_share=("const", 0.0), deaths=("tri", 30, 60, 100),   # 116 (USNI, B2) to 400+ (Navias and Hooton, A2) killed over the war
        chokepoint="Hormuz", year=1987,
        gdp=("tri", 16.3, 17.2, 18.1),           # World Bank world GDP 1987 (approx.)
        oil=("const", 61.0), p0=("const", 18.6),  # world oil demand (IEA/BP approx.); Brent May 1987 (FRED, A1)
        F=("tri", 4.0, 6.0, 8.0),                 # Hormuz oil flow, >7 to <4 mb/d (USIP Iran Primer, B2)
        lost=("tri", 0.15, 0.25, 0.45),           # 25% fall in Gulf shipping (Strauss, B2); 45% oil-flow fall (USIP)
        bypass=("tri", 1.0, 1.5, 2.5),            # Saudi Petroline (1.85 mb/d, 1981) and Iraq-Turkey line (est.)
        spare=("tri", 1.0, 2.5, 4.0),             # OPEC spare capacity reachable without Hormuz (est.; large in 1980s)
        stocks=("const", 0.0),                    # no IEA collective action in 1984-88
        dur=("const", 1.0),
        V=("const", 0.0), divert=("const", 0.0), days=("const", 0.0), frise=("const", 0.0),
        Vnon=("const", 0.0), va=("const", 0.0), tfrise=("uni", 0.0, 0.5),   # tanker freight: no index found
        premium=("tri", 3.0, 5.0, 7.5),           # % hull: Lloyd's List (B2); Strauss 7.5% Kharg (B2)
        hull=("tri", 10, 20, 30), transits=("tri", 6000, 9000, 12000),   # derived: 178 attacks / <2% hit rate
        applic=("const", 1.0),
        lost_ships=("tri", 5, 11, 20),            # 55 of 239 tankers lost over the war (Strauss, B2)
        attacks=("tri", 169, 178, 181),           # Lloyd's via UPI (B3); USNI Proceedings (B2)
        coop={},                                  # convoys were bilateral (US-Kuwait); no measurable mechanism
    ),
    "hormuz_2026": dict(
        label="Hormuz: 2026 closure", lng_share=("tri", 0.17, 0.20, 0.22), deaths=("tri", 20, 30, 45),   # Qatar+UAE ~20% of world LNG (IEA); 24 seafarers dead by mid-Oct (IMO via AFP, C1)
        chokepoint="Hormuz", year=2026,
        gdp=("tri", 114, 120, 126), oil=("const", 104.0), p0=("const", 71.4),   # Brent 27 Feb (FRED, A1)
        F=("tri", 20.0, 20.9, 21.5),              # EIA 1H25 (A1)
        lost=("tri", 0.55, 0.75, 0.90),           # yearly average: <10% of exports in March (IEA, A1) to ~60-75% down in Nov (UKMTO; Lloyd's List)
        bypass=("tri", 2.5, 4.0, 5.5),            # extra via Saudi East-West (Yanbu 4.5-5 mb/d) + UAE ADCOP 1.5-1.8 (Kpler; Argus)
        spare=("tri", 0.5, 1.0, 2.0),             # spare outside the Gulf (est.; most OPEC spare sits behind Hormuz)
        stocks=("tri", 1.2, 1.7, 2.2),            # IEA 400 mb over ~240 days (IEA, A1) - COOPERATION
        dur=("tri", 0.75, 0.83, 1.0),             # 28 Feb to year end
        V=("const", 0.0), divert=("const", 0.0), days=("const", 0.0), frise=("const", 0.0),
        Vnon=("tri", 0.25, 0.40, 0.60), va=("uni", 0.10, 0.30),  # LNG + non-oil cargo through Hormuz (est.)
        tfrise=("tri", 1.0, 3.0, 6.0),            # VLCC rates up to +1,041% at peak; yearly average lower (Clarksons, C2)
        premium=("tri", 5.0, 7.5, 10.0),          # Lloyd's List (B2); S&P/Marsh (B1)
        hull=("tri", 30, 60, 100), transits=("tri", 2500, 3500, 6600),
        applic=("const", 1.0), lost_ships=("tri", 1, 4, 10),
        attacks=("tri", 93, 140, 200),            # IMO via Seatrade (C2); AFP via Ahram (C1)
        coop={"stocks": "zero", "escort_lost": ("uni", 0.0, 0.08), "premium_backstop": ("uni", 1.0, 1.3)},
    ),
    "suez_1970": dict(
        label="Suez: 1967-75 closure", deaths=("const", 0.0),
        chokepoint="Suez/Red Sea", year=1970,
        gdp=("tri", 3.1, 3.4, 3.7), oil=("const", 47.0), p0=("const", 1.8),   # posted price era (est.)
        F=("tri", 2.0, 3.0, 4.0), lost=("tri", 0.0, 0.03, 0.10),   # oil rerouted round the Cape, little lost (est.)
        bypass=("const", 0.0), spare=("const", 0.0), stocks=("const", 0.0), dur=("const", 1.0),
        # canal trade: 15% of world seaborne trade in 1966 (CIA, B2); world exports ~US$0.32tn in 1970
        V=("tri", 0.019, 0.032, 0.048), divert=("const", 1.0), days=SUEZ_DAYS,   # network model
        frise=("tri", 0.1, 0.3, 1.0),             # tanker rates "doubled" in 1967 (NYT via blog, C3), then fell
        Vnon=("const", 0.0), va=("const", 0.0), tfrise=("const", 0.0),
        premium=("const", 0.0), hull=("const", 0.0), transits=("const", 0.0), applic=("const", 0.0),
        lost_ships=("const", 0.0), attacks=None, closed=True,
        egypt_tolls=("tri", 0.20, 0.25, 0.30),    # US$bn a year, UN study via AP (B1)
        coop={},                                  # clearance shortened the closure; annual loss unchanged
    ),
    "redsea_2024": dict(
        label="Red Sea: 2023-26 Houthi crisis", deaths=("tri", 2.0, 3.5, 5.0),   # 6-8 seafarers killed to mid-2025 (Iran International, C3; Dawn, C3)
        chokepoint="Suez/Red Sea", year=2024,
        gdp=("tri", 105, 111, 117), oil=("const", 103.0), p0=("const", 80.0),
        F=("tri", 8.0, 8.6, 9.3), lost=("tri", 0.0, 0.03, 0.08),   # oil rerouted (EIA, A1)
        bypass=("const", 0.0), spare=("const", 0.0), stocks=("const", 0.0), dur=("const", 1.0),
        V=("tri", 0.8, 1.0, 1.2),                 # ~US$1tn of trade via Suez a year (common estimate, est.)
        divert=("tri", 0.42, 0.50, 0.70),         # UNCTAD (A1); IMF (A1)
        days=SUEZ_DAYS,                           # network model (literature: 10-14 days)
        frise=("tri", 0.5, 1.0, 2.0),             # Drewry WCI +246% at peak (B2); yearly average lower
        Vnon=("const", 0.0), va=("const", 0.0), tfrise=("uni", 0.0, 0.5),
        premium=("tri", 0.5, 1.0, 3.0),           # Lloyd's List (B2); Insurance Journal/Reuters (B2)
        hull=("tri", 40, 60, 90), transits=("tri", 11000, 13200, 15000), applic=("uni", 0.5, 1.0),
        lost_ships=("tri", 1.0, 1.3, 2.0),        # about 4 sunk in 3 years (AP, B1)
        attacks=("tri", 87, 100, 160),            # Seatrade (C2); Lloyd's List (B2)
        egypt_tolls=("tri", 4.0, 6.0, 7.0),       # US$bn a year lost (IMF via Al Jazeera, B2; Sisi via Reuters, B2)
        coop={"escort_divert": ("uni", 0.0, 0.10), "escort_sink": ("uni", 1.0, 2.0),
              "strike_premium": ("uni", 1.0, 3.0)},   # strikes RAISED premiums (Lloyd's List, B2)
    ),
    "malacca_2005": dict(
        label="Malacca: piracy peak (2000-05)", deaths=("tri", 0.0, 2.0, 8.0),   # est.; kidnappings peaked in 2004
        chokepoint="Malacca", year=2005,
        gdp=("tri", 45, 47.8, 50), oil=("const", 84.0), p0=("const", 55.0),
        F=("const", 15.0), lost=("const", 0.0), bypass=("const", 0.0), spare=("const", 0.0),
        stocks=("const", 0.0), dur=("const", 1.0),
        V=("const", 0.0), divert=("const", 0.0), days=("const", 0.0), frise=("const", 0.0),
        Vnon=("const", 0.0), va=("const", 0.0), tfrise=("const", 0.0),
        trip_cost=("logu", 5e3, 1.5e5),           # US$ per trip: RSIS ~5,000 (B2) to Maritime Executive ~150,000 (C2)
        transits=("tri", 55000, 60000, 65000), applic=("uni", 0.1, 0.5),
        listed_share=("uni", 0.3, 0.6),           # JWC listing June 2005 - Aug 2006 (RSIS, B2; inforMARE, C1)
        theft=("logu", 1e4, 2e5),                 # US$ per incident (est.)
        lost_ships=("const", 0.0), hull=("const", 0.0), premium=("const", 0.0),
        attacks=("const", 75),                    # 2000, Malacca Strait (ICC-IMB, A1); transits 55,957 (IALA, B2)
        coop={},
    ),
    "malacca_2008": dict(
        label="Malacca: 2008", deaths=("tri", 0.0, 0.2, 1.0),
        chokepoint="Malacca", year=2008,
        gdp=("tri", 61, 64, 67), oil=("const", 86.0), p0=("const", 95.0),
        F=("const", 15.0), lost=("const", 0.0), bypass=("const", 0.0), spare=("const", 0.0),
        stocks=("const", 0.0), dur=("const", 1.0),
        V=("const", 0.0), divert=("const", 0.0), days=("const", 0.0), frise=("const", 0.0),
        Vnon=("const", 0.0), va=("const", 0.0), tfrise=("const", 0.0),
        trip_cost=("logu", 5e3, 1.5e5), transits=("tri", 65000, 75000, 85000), applic=("uni", 0.1, 0.5),
        listed_share=("const", 0.0),              # delisted 7 Aug 2006
        theft=("logu", 1e4, 1e5), lost_ships=("const", 0.0), hull=("const", 0.0), premium=("const", 0.0),
        attacks=("tri", 2, 5, 8),                 # ICC-IMB (A1); RSIS (B2)
        coop={"relist": ("uni", 0.3, 1.0), "attack_mult": ("uni", 1.0, 1.5)},  # without patrols: listing stays
    ),
    "malacca_2025": dict(
        label="Malacca: 2025", deaths=("tri", 0.0, 0.2, 1.0),
        chokepoint="Malacca", year=2025,
        gdp=("tri", 111, 117, 123), oil=("const", 104.0), p0=("const", 75.0),
        F=("const", 23.2), lost=("const", 0.0), bypass=("const", 0.0), spare=("const", 0.0),
        stocks=("const", 0.0), dur=("const", 1.0),
        V=("const", 0.0), divert=("const", 0.0), days=("const", 0.0), frise=("const", 0.0),
        Vnon=("const", 0.0), va=("const", 0.0), tfrise=("const", 0.0),
        trip_cost=("logu", 5e3, 1.5e5), transits=("const", 102525), applic=("uni", 0.1, 0.5),
        listed_share=("const", 0.0), theft=("logu", 1e3, 5e4),
        lost_ships=("const", 0.0), hull=("const", 0.0), premium=("const", 0.0),
        attacks=("tri", 1, 108, 108),             # ReCAAP ISC (A1): 108 in both straits, 1 in Malacca itself
        coop={"attack_mult": ("uni", 1.0, 1.4)},  # without ReCAAP/IFC information sharing (est.)
    ),
    "malacca_2026": dict(
        label="Malacca: 2026 (Jan-Sep)", deaths=("tri", 0.0, 0.1, 1.0),
        chokepoint="Malacca", year=2026,
        gdp=("tri", 114, 120, 126), oil=("const", 104.0), p0=("const", 90.0),
        F=("tri", 16.6, 18.0, 23.2), lost=("const", 0.0), bypass=("const", 0.0), spare=("const", 0.0),
        stocks=("const", 0.0), dur=("const", 1.0),
        V=("const", 0.0), divert=("const", 0.0), days=("const", 0.0), frise=("const", 0.0),
        Vnon=("const", 0.0), va=("const", 0.0), tfrise=("const", 0.0),
        trip_cost=("logu", 5e3, 1.5e5), transits=("const", 100000), applic=("uni", 0.1, 0.5),
        listed_share=("const", 0.0), theft=("logu", 1e3, 5e4),
        lost_ships=("const", 0.0), hull=("const", 0.0), premium=("const", 0.0),
        attacks=("tri", 1, 31, 42),               # ReCAAP via SAFETY4SEA (C2): 23 to Sept, ~31 a year
        coop={"attack_mult": ("uni", 1.0, 1.4)},
    ),
}

# ---------------------------------------------------------------- 2027 outlook (if the disruption continues)
OUTLOOK = {
    "Hormuz": dict(
        label="Hormuz 2027", base="hormuz_2026", state_now=1,
        override=dict(lost=("tri", 0.30, 0.55, 0.80),     # Nov 2026: ~46 transits/day vs 129 normal (UKMTO; Lloyd's List)
                      bypass=("tri", 3.5, 5.0, 7.0),      # UAE West-East line (+1.5 mb/d) due mid-2027 (Argus; Kpler)
                      stocks=("tri", 0.5, 1.5, 2.5),      # ~1.1bn bbl IEA public stocks left (IEA, Oct 2026)
                      dur=("const", 1.0), premium=("tri", 2.0, 5.0, 8.0),
                      gdp=("tri", 118, 124, 130), p0=("const", 85.0), tfrise=("tri", 0.5, 1.5, 3.0),
                      attacks=("tri", 50, 120, 250), transits=("tri", 8000, 15000, 25000))),
    "Suez/Red Sea": dict(
        label="Suez/Red Sea 2027", base="redsea_2024", state_now=1,
        override=dict(divert=("tri", 0.20, 0.34, 0.50),   # Oct 2026: transits 34% below pre-crisis (Lloyd's List)
                      frise=("tri", 0.2, 0.5, 1.0), premium=("tri", 0.3, 0.7, 1.5),
                      gdp=("tri", 118, 124, 130), attacks=("tri", 10, 40, 120))),
    "Malacca": dict(
        label="Malacca 2027", base="malacca_2026", state_now=0,
        override=dict(gdp=("tri", 118, 124, 130)),
        # the "major disruption" for Malacca has never happened: a closure would reroute via Lombok/Sunda
        closure=dict(V=("tri", 3.0, 4.0, 5.0), divert=("const", 1.0), days=MALACCA_DAYS,
                     frise=("tri", 0.1, 0.3, 0.6), dur=("uni", 0.1, 0.5))),
}

# ---------------------------------------------------------------- disruption history for the Markov chain
# 1 = a year in which the route lost more than about 10% of its normal traffic. Window 1950-2026.
HISTORY = {
    "Hormuz": [1984, 1985, 1986, 1987, 1988, 2026],
    "Suez/Red Sea": [1956, 1957] + list(range(1967, 1976)) + [2023, 2024, 2025, 2026],
    "Malacca": [],
}
HISTORY_START = 1950

# ---------------------------------------------------------------- countries (approximate, 2025)
# GDP US$tn; net oil imports mb/d (negative = net exporter); share of each chokepoint's flow received.
# Sources: Hormuz destination shares EIA Q1 2025 via Visual Capitalist (China 37.7, India 14.7, Korea 12.0,
# Japan 10.9); Malacca shares from Vortexa via Al-Monitor (China ~75% of seaborne crude via Malacca);
# GDP and net-import values are rounded estimates (est.) to be checked against IMF/IEA data.
COUNTRIES = {
    #             gdp   net_imp  hormuz  malacca  suez_trade
    "China":       (19.0, 11.0, 0.377, 0.45, 0.25),
    "India":       (4.1,  4.9,  0.147, 0.02, 0.08),
    "Japan":       (4.2,  2.6,  0.109, 0.15, 0.05),
    "South Korea": (1.8,  2.7,  0.120, 0.15, 0.04),
    "EU":          (19.5, 9.5,  0.040, 0.01, 0.40),
    "USA":         (30.5, -1.5, 0.020, 0.01, 0.05),
    "Rest of world": (38.0, 3.0, 0.187, 0.21, 0.13),
}
