"""Country module v2: 24 economies built from data/countries.csv (2025 pre-closure baselines).

For a disruption with oil price rise dP (fraction), gas price rise dPg, share of the route's flow lost, and
duration dur (years), each economy gets:
  oil_bill   = net oil imports x 365 x P0 x dP x dur                    (terms-of-trade loss; negative = gain)
  lng_bill   = LNG imports (bcm -> MMBtu) x gas price x dPg x share of LNG from Qatar/UAE-type exposed sources
               (economy-specific exposure, plus world price spill-over on the rest of its LNG at half weight)
  supply_gap = physically missing crude = net imports x route share x lost share (mb/d)
  cover_days = strategic stock days x net imports / supply_gap  (how long stocks cover the hole)
  exporters  = lost revenue on barrels that cannot leave (Hormuz exports above bypass capacity) minus the
               windfall on barrels that still get out at a higher price
  inflation  = 0.4 pp per sustained 10% oil price rise (IMF WEO rule of thumb), scaled by oil intensity
                 relative to the world average, and capped at 3x
  vulnerability index (0-100) = 0.4 x total loss as % GDP (scaled) + 0.3 x (1 - stock cover) + 0.3 x route share
All of this is a first-order (direct-exposure) accounting: it ignores second-round trade and financial links.
"""
import csv, os
import numpy as np

P0 = 71.4                      # Brent before the 2026 closure (USD/bbl)
GAS_P0 = 11.0                  # Asian LNG spot before closure (USD/MMBtu, est.)
BCM_TO_MMBTU = 35.7e6
WORLD_INTENSITY = 0.30         # world oil use per $1,000 GDP (bbl), rough (100 mb/d / ~120 tn)


def _f(x):
    try:
        return float(str(x).split()[0])
    except (ValueError, IndexError):
        return None


def load(path=os.path.join(os.path.dirname(__file__), "data", "countries.csv")):
    rows = []
    for r in csv.DictReader(open(path)):
        if r["economy"] == "European Union":
            continue           # the EU row overlaps Germany/France/Italy; kept in the data file for reference
        rows.append(dict(economy=r["economy"], gdp=_f(r["gdp_usd_bn"]), net_imp=_f(r["net_oil_imports_mbd"]) or 0.0,
                         hormuz=_f(r["hormuz_share_crude_imports"]) or 0.0,
                         malacca=_f(r["malacca_share_crude_imports"]) or 0.0,
                         suez=_f(r["suez_babelmandeb_share_crude_imports"]) or 0.0,
                         lng=_f(r["lng_imports_bcm"]) or 0.0, lng_q=_f(r["lng_share_qatar_uae"]) or 0.0,
                         stock_days=_f(r["strategic_stock_days"]), intensity=_f(r["oil_intensity_bbl_per_1000usd"]),
                         trade_suez=_f(r["suez_redsea_trade_share"]) or 0.0,
                         hz_exp=_f(r["hormuz_exports_mbd"]) or 0.0, bypass=_f(r["bypass_capacity_mbd"]) or 0.0,
                         confidence=r["confidence"]))
    return rows


def impact(route, dP, lost, dur, dPg=0.0, freight_pct_gdp=0.0):
    """route: 'hormuz' | 'suez' | 'malacca'. freight_pct_gdp: world trade-cost loss (% world GDP) for the
    route, shared by each economy's Suez/Red Sea trade share (or GDP weight where unknown)."""
    rows = load()
    out = {}
    for r in rows:
        bn = lambda mbd, price_rise: mbd * 365 * P0 * price_rise * dur / 1000      # USD bn
        oil = bn(max(r["net_imp"], 0), dP)
        if r["net_imp"] < 0:                     # exporter
            stuck = max(0.0, r["hz_exp"] - r["bypass"]) * lost if route == "hormuz" else 0.0
            sold = -r["net_imp"] - stuck
            oil = bn(stuck, 1.0) - bn(sold, dP)  # lost revenue minus windfall
        lng_bn = r["lng"] * BCM_TO_MMBTU * GAS_P0 * dPg * dur * (r["lng_q"] + 0.5 * (1 - r["lng_q"])) / 1e9
        share = r[route] if r["net_imp"] > 0 else 0.0
        gap = max(r["net_imp"], 0) * share * lost
        cover = (r["stock_days"] * r["net_imp"] / gap) if (gap > 0 and r["stock_days"]) else None
        frt = 0.0
        if freight_pct_gdp:
            frt = freight_pct_gdp / 100 * r["gdp"] * (r["trade_suez"] / 0.2 if r["trade_suez"] else 1.0)
        total = oil + lng_bn + frt
        pct = total / r["gdp"] * 100
        infl = min(3.0, (r["intensity"] or WORLD_INTENSITY) / WORLD_INTENSITY) * 0.4 * dP * 10 if r["net_imp"] > 0 else 0.0
        cover_term = 1.0 if cover is None and gap > 0 else (0.0 if cover is None else max(0.0, 1 - cover / 365))
        vul = 100 * (0.4 * min(1.0, max(pct, 0) / 3) + 0.3 * cover_term + 0.3 * share)
        out[r["economy"]] = dict(oil_bn=round(oil, 1), lng_bn=round(lng_bn, 1), freight_bn=round(frt, 1),
                                 total_bn=round(total, 1), pct_gdp=round(pct, 2), supply_gap_mbd=round(gap, 2),
                                 stock_cover_days=None if cover is None else round(cover),
                                 inflation_pp=round(infl, 2), vulnerability=round(vul, 1),
                                 confidence=r["confidence"])
    return dict(sorted(out.items(), key=lambda kv: -kv[1]["vulnerability"]))


if __name__ == "__main__":
    import json
    print(json.dumps(impact("hormuz", dP=0.31, lost=0.75, dur=0.83, dPg=0.6), indent=0)[:3000])
