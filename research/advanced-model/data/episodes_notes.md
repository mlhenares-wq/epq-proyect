# Data notes: episodes, monthly 2026 and context series

Compiled 29 November 2026 from about 35 standard web searches (search snippets only; no page was opened in full) plus the existing data books in `research/data/` (`hormuz-data.md`, `suez-redsea-data.md`, `malacca-data.md`). **Every figure should be checked on the original page before it is quoted.** URLs are the ones the searches or the earlier data books returned. None were constructed.

## Files

| File | Layout | Rows |
|---|---|---|
| `episodes.csv` | One row per episode (E01–E15), wide, with `source`, `url`, `confidence` | 15 |
| `monthly_2026.csv` | Long format: `month, variable, value, unit, measure_type, source, url, confidence, notes`. Pivot on `variable` to get a wide table. Conflicting values are kept as separate rows | 52 |
| `context_series.csv` | One row per year, with a confidence column for each field | 15 |

Confidence scale: **high** means two consistent sources or an official primary source. **medium** means one credible source, or a secondary report of an official figure. **low** means unverified, derived, recalled or single-blog. "NO DATA FOUND" means nothing usable was found. No gap was filled by estimation, except the derived values that are flagged as such.

## Main conflicts

1. **Brent in 2026, futures vs physical.** EIA spot monthly averages (Apr $117, Oct $124) sit well above ICE futures levels reported in the press (Apr peak ~$120–126; mid-Oct ~$107–110). World Bank/FIPI gives April at $101.09. Daily dated/spot peaks were $138 on 7 Apr and $131 on 15 Sep (EIA). Pick one series (EIA spot or ICE front month) and use it throughout.
2. **May 2026 Brent.** FIPI gives $107.11 (World Bank), but APA reports that the World Bank average *fell* 10.7% in May. EIA-derived ~$107.
3. **Hormuz transit counts.** The baseline ranges from 85 to 141 per day depending on the tracker and vessel scope. October 2026 is 550 (Lloyd's List Intelligence) vs 750 (S&P Global, observed plus assumed). US/CENTCOM counts are far above the AIS counts. The PortWatch monthly figures for Jan–Aug come from a third-party compilation (GlobalMilitary.net), not from the IMF directly.
4. **Suez transits in October 2026.** 1,490 (Suez Canal Authority) vs 1,338 (LLI). The difference is in scope, not an error.
5. **1990 peak.** ~$40 spot (Econlib) vs $46 (Wikipedia); October monthly average ~$36.
6. **Tanker War premiums.** 7.5% of hull at Kharg in 1984 (Strauss Center) vs a "~5% Tanker War rate" (Lloyd's List retrospective). The May 1984 rise is reported as "doubled" in one source and "trebled" in another.
7. **1967 freight.** "Doubled" vs "quadrupled": both figures come from blog-level sources.
8. **Drewry WCI in August 2026.** $3,159 (4 Aug) and $4,526 (20 Aug, +4% w/w) cannot both be right.
9. **Somali piracy cost in 2011.** $6.9bn is sourced. The commonly quoted $6.6bn was not found.
10. **Red Sea pre-crisis war-risk premium.** ~0.05% vs ~0.5% of hull, depending on source.

## Main gaps

- **Pre-1987 oil prices.** There is no market Brent series for 1956, 1967 or 1984. Posted prices were administered, so the 1-week and 1-month oil changes for E01–E03 are blank.
- **1-month oil change.** Missing for 1990 (check FRED MCOILBRENTEU for Aug/Sep 1990), May/June 2019, Ever Given and February 2022. FRED daily Brent (DCOILBRENTEU, from 1987) can fill all of these.
- **Freight indices.** No index values for 1956, 1967, the Tanker War, 1990, Ever Given or Panama (LPG/LNG). The container index for 2021 was not collected.
- **War-risk premiums.** None for 1956, 1967, 1990 or Panama (not applicable there). The Somali piracy cost is only available as aggregate insurance cost, not as % of hull.
- **Economic-cost estimates.** No official estimate was found for 1984, 1987, 1990, the 2019 attacks, Abqaiq, 2022 or the July 2026 blockade. The IMF Oct 2026 figure (−0.9pp) is a *scenario* (oil at ~$110), not an outturn.
- **2026 monthly series.** PortWatch Hormuz counts for Sep–Nov; Suez SCA counts for Jan–Jul and Sep; a monthly Red Sea attack series (ACLED Data Explorer is the place to look); IEA monthly release tranches (Apr–Aug); OECD commercial stock *levels* (only monthly changes found). The month to which the Nov OMR's OECD change (−47 mb) refers is unclear.
- **Context series.** Most values are **recalled** from the Energy Institute Statistical Review and World Bank WDI, not verified in this session, and are marked low. World GDP for 1956 is not in WDI (the series starts in 1960). Oil demand for 1956 is not in the EI series (which starts in 1965). OPEC spare capacity for 1973–2000 and 2015 was not found. The EIA series from 1970 (June 2022 report) is the source to use. No aggregate figure for IEA stocks in days of net imports was found for any year. Only country figures for Dec 2025 were found (Japan ~200, Korea ~208, Australia 49) and the 90-day rule.
- **Oil intensity** is derived (demand × 365 / nominal GDP). Because GDP is nominal, the very high values for 1967–73 mostly reflect price levels, not physical efficiency. Use constant-dollar GDP if the model needs a real intensity trend.

## Episode-specific cautions

- E13 (Hormuz 2026) and E14 (Houthi blockade) overlap from July 2026. Price moves after 20 July cannot be split between them.
- E14: the Houthis "reportedly ceased" attacks around 11 Nov 2026 (AP via Xeneta/Seapower). This is not confirmed.
- E05 (1990) and E08 (Abqaiq) are supply-shock comparisons, not chokepoint closures. E15 (Singapore 2025) is a "null" case: incidents rose sharply but there was no market reaction.
- Derived values (for example a pre-event level computed from a reported % move, or a monthly average implied by EIA "X higher than" statements) are labelled "derived" in the CSVs.
