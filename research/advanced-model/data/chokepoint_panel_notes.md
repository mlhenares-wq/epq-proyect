# Chokepoint panel: notes, gaps and conflicts

Files: `chokepoint_panel.csv` (33 episodes, 1950–Nov 2026) and `chokepoints.csv` (12 baseline rows). Compiled 29 Nov 2026 from standard web searches. The EIA site could not be opened directly from this session (the host was blocked). EIA figures therefore come from search-result extracts of the EIA *World Oil Transit Chokepoints* page (updated 3 Mar 2026), not from the page itself.

## Episodes per chokepoint
Hormuz 5 · Bab el-Mandeb/Red Sea 6 · Suez 4 · Malacca 1 · Singapore 1 · Panama 3 · Turkish Straits 4 · Gibraltar 0 · Dover 0 · Danish 0 · Taiwan 7 · Lombok/Sunda 2.

## How the threshold was applied
- The rows include closures, sustained attack or piracy campaigns, and falls of about 10% or more lasting at least a month. Some events fail the threshold but are kept because the brief asked for them. These are marked in `traffic_lost` or `confidence`:
  - Ever Given (6 days).
  - Panama 1989 (1 day).
  - Nassia 1994 (about 5 days).
  - The Turkish tanker queue of Dec 2022 (about 8 days).
  - Saudi suspension at Bab el-Mandeb in 2018 (about 1 week).
  - Taiwan drills.
  - Malacca and Singapore piracy, which caused no fall in traffic.
- Taiwan drills, piracy and the 1964 and 1988 Indonesian episodes have **no measured traffic loss**. An empty `traffic_lost_low`/`high` means that no figure was found. It does not mean zero, and `0%` is written only where sources say traffic was not affected.
- Bosporus 2022: transits fell 8.8% for the year, just under the threshold. The row is kept because of the Montreux warship closure.

## Conflicts between sources
- **Hormuz 2026:** vessel counts and oil flows disagree sharply.
  - In Oct 2026, vessel transits were about 8–40% of pre-war levels.
  - Crude flows were about 74–90% of pre-war, helped by dark transits, ship-to-ship transfers, Gulf of Oman loadings and Red Sea bypass exports.
  - The pre-war baseline is given as about 73/day (PortWatch, tankers and cargo), about 110/day (S&P) or about 120/day (Lloyd's List).
  - The panel uses two rows: a closure from Mar to Jun 2026 (108 days, ended by a US–Iran memorandum) and a renewed attack campaign from Jun 2026 that is still going on.
  - The exact June dates and the July–Sept sequence are only partly verified.
- **Tanker War:** USIP says Hormuz oil fell from more than 7 mb/d to less than 4 mb/d (1984–87). The Strauss Center says fewer than 2% of transiting ships were disrupted. Both appear as the range. The ship-attack count is 451 (USIP), against 259 tankers for 1984–87 (USNI).
- **Suez 1956–57:** the reopening is dated Mar 1957 by Britannica and HISTORY, and Apr 1957 by other sources. Apr 1957 is used.
- **Suez 2024:** the fall is about 50% by ship count, 45% by oil volume (EIA) and 61% by revenue. The 2026 shortfall of about 35–40% below 2023 is derived by dividing roughly 26,000 transits by 12 months. No source states it directly.
- **Ever Given:** the queue is given as 369 ships (Wikipedia) or 453 (Bloomberg).
- **Nassia 1994:** closure of about 5 days (OGJ, Smithsonian) or more than a week (Turkish MFA).
- **Bab el-Mandeb 1973:** some writers treat it as a full closure, others say only Israel-bound ships were stopped (Horn Review). The end date is 1 Nov or 18 Nov 1973.
- **EIA revisions:** the June 2024 edition gave Malacca 23.7 mb/d for 2023. The Mar 2026 edition gives 24.0 for 2023 and 22.5 for 2024. The newer series is used.
- **Malacca share of world trade:** "about 40%" in 2026 Reuters copy, which is probably an overstatement. It is about 29% of seaborne *oil* (EIA).

## Gaps (not verified, so not included or marked low)
- **Gibraltar, Dover, Danish Straits:** searches found no episode that met the criteria. Shadow-fleet tension and Russian naval incidents in the Danish Straits (2024–26) caused no traffic fall that could be found. COVID-19 in 2020 may have cut traffic by 10% or more at several chokepoints, but this was not checked.
- **Hormuz 1990–91:** the often-quoted loss of about 4.3 mb/d from Iraq and Kuwait was not verified. Net Hormuz flow may not have fallen, because Saudi output rose. Confidence is low.
- **Hormuz Nov 2026:** the latest items found date from about 12 Nov 2026 (ceasefire talks failed, attacks continuing). The episode end is recorded as "ongoing".
- **Red Sea:** no source was found for a Houthi pause after the Oct 2025 Gaza ceasefire, beyond a 2026 source that mentions a "roughly half-year hiatus" before Jul 2026. Status after Sept 2026 was not verified.
- **Panama:**
  - 2026 El Niño restrictions: outcome after Sept 2026 not verified, and the row is borderline against the 10% threshold.
  - Earlier draft restrictions (1997–98, 2016, 2019–20) and the Dec 2010 flood closure were not searched or verified, so they are omitted.
- **Malacca/Singapore:**
  - A 2026 knock-on fall in Malacca oil flows from the Hormuz closure is plausible but no data was found, so it is omitted.
  - The 1975 Showa Maru grounding, the 1997 haze, and the 2014–15 tanker-siphoning wave were not verified.
- **Taiwan:**
  - The 1954–55 and 1958 crisis rows rest on standard Wikipedia references that were not opened in this session, so confidence is low.
  - Joint Sword (Apr 2023) and Strait Thunder-2025A (Apr 2025) are omitted because their effect on shipping was not checked.
  - No 2026 PLA exercise was found.
- **Naval operations:** Atalanta, CTF-151 and Ocean Shield (Somalia), EMASOH/Agenor (Hormuz) and the 1974 Suez mine-clearance operation names come from general knowledge. They were not confirmed in this session, and the CSV says so.
- **Baseline table:**
  - Detour days (Cape route, Lombok, Scotland, Cape Horn) and the shares of world trade for Suez and Panama are commonly cited but were **not verified**, and are flagged in the CSV.
  - Annual transits for Gibraltar, Taiwan and Lombok are daily PortWatch snapshots multiplied by 365, taken from a third-party aggregator.
  - The Malacca and Singapore annual transit counts were not found.
- **`littoral_war` field:** this is a judgement call. For the Turkish Straits in 2022, Turkey was not at war but the Black Sea littoral states were. For the Red Sea in 1984, there was no interstate war, but Ethiopia had armed insurgencies.
