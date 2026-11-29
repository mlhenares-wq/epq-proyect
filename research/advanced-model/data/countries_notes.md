# Notes on `countries.csv`

Compiled 29 November 2026 from about 40 standard web searches. No source page could be opened in full (WebFetch is blocked in this environment), so **every figure comes from search-result snippets or from the existing data books in `research/data/`**. Check each value against the original before quoting it. Each URL in the CSV appeared in a search result; none was constructed by hand.

## How to read the file

- One row per economy (24 rows, including the EU as a whole).
- `gdp_year` is 2025 for all rows; `oil_year` is 2024 for all rows; `lng_year` is given per row.
- `confidence` is the overall grade for the row (high / medium / low). `est_fields` lists every column in that row whose value is **est.**, meaning it could not be verified from a snippet, was derived by arithmetic, or rests on a single secondary source. No row is graded "high", because no page was read in full.
- `n/a` means the column does not apply (for example, import shares for net exporters, or LNG shares for countries that import no LNG). A blank means **NO DATA FOUND**.
- Shares are fractions (0–1) of **crude** imports by volume, unless the note says otherwise.

## Column methods

| Column | Method |
|---|---|
| `gdp_usd_bn` | IMF WEO October 2025 database, 2025 estimates (one vintage used for all rows). Later vintages differ: see the conflicts below. The EU value (21,000) is an estimate. |
| `oil_consumption_mbd` | Energy Institute Statistical Review 2025 (2024 data). Only the US (19.0), China (16.4), India (5.6) and Saudi Arabia (3.96, BP/EI series via CEIC) were confirmed by snippets. All other values are est., rounded from the EI series. |
| `net_oil_imports_mbd` | Crude plus products, negative for net exporters. Mostly derived (consumption minus production, or crude imports minus product net exports), so est. except Kuwait (MEES) and the US (EIA/USAFacts arithmetic). |
| `hormuz_share_crude_imports` | Best estimate of the share of crude imports that left the Gulf through Hormuz in 2025. |
| `malacca_share_crude_imports` | Share of crude imports that pass the Strait of Malacca / Singapore Strait. Only China has a published figure. Japan, Korea and Taiwan are est. (some laden VLCCs use the Lombok and Makassar straits instead). |
| `suez_babelmandeb_share_crude_imports` | Share of crude imports that pass Bab el-Mandeb and/or Suez/SUMED. All values est. except as noted. |
| `lng_imports_bcm` | Converted at 1 Mt LNG ≈ 1.36 bcm and 1 Bcf/d ≈ 10.35 bcm/yr. |
| `lng_share_qatar_uae` | Share of LNG imports from Qatar plus the UAE (i.e. through Hormuz). |
| `strategic_stock_days` | Government plus obligated industry stocks, in days of net imports (IEA basis) where available. Non-IEA countries use national or analyst figures on whatever basis was published (often days of consumption). |
| `oil_intensity_bbl_per_1000usd` | `oil_consumption_mbd × 365 / gdp_usd_bn`, i.e. barrels per US$1,000 of GDP. **Note: 2024 oil consumption over 2025 GDP**, so values are slightly understated for fast-growing economies. |
| `suez_redsea_trade_share` | Only India has a country figure. The 0.40 in the EU, Germany, France and Italy rows is BCG's share of **Asia–Europe** trade that used the Red Sea before 2023, not a share of each country's total trade. |
| `hormuz_exports_mbd`, `bypass_capacity_mbd` | Exporter rows only. See `exporter_notes`. |

## Values that are estimates (summary)

- **All oil consumption values** except the US, China, India and Saudi Arabia.
- **All net oil import values** except Kuwait and (by derivation) the US.
- **Malacca shares** for every economy except China; **Suez/Bab el-Mandeb crude shares** for every economy.
- **Hormuz crude shares** for Singapore, Indonesia, Bangladesh, Egypt, Turkey, Germany, France, Italy, the UK and the EU.
- **LNG volumes** for Japan (65–66 Mt assumed), Singapore, Thailand, Turkey, Germany, France, the UK, the UAE and Kuwait. **LNG Qatar/UAE shares** for Japan (UAE part), Singapore, Thailand, Egypt, Turkey, France, Italy (2025), the UK and Kuwait.
- **Stock days** for Germany, Italy, the UK, Turkey, the EU, Bangladesh, Indonesia and Pakistan; Singapore and Egypt are blank (NO DATA FOUND).
- **GDP** for the EU, Iran, Singapore, Bangladesh and Egypt (vintage spread is wide; see below).
- Derived figures: Taiwan LNG (8.4 Mt ÷ 0.35), Bangladesh LNG (3.6 Mt ÷ 0.63), Egypt wheat via the Turkish Straits (Russia 55% + Ukraine 32%, all shipped from Black Sea ports), India `suez_babelmandeb_share` (Russian share of imports, most of it routed via Suez).

## Conflicts between sources

| Item | Value A | Value B | Treatment |
|---|---|---|---|
| China Hormuz share of crude imports | 39% of seaborne imports in 2025 (Vortexa via bne IntelliNews) | 51% of seaborne, ~35% of total supply (another analysis); Middle East 52% of crude (Kpler) | 0.45 used, range 0.39–0.51. Part of the gap is whether Iranian barrels are counted. |
| China oil consumption | 16.4 mb/d (2024, EI 2025 via TBS) | 17.36 mb/d (2025, EI 2026 via Rigzone) | 2024 value used. The jump of ~1 mb/d looks too large for demand alone and may include stockbuilding; check the EI workbook. |
| China Malacca share | ~75% of seaborne crude (Vortexa, existing data book) | ~80% of oil imports (Asia Times) | 0.70 of all crude imports used, allowing for pipeline imports from Russia and Kazakhstan. |
| Japan Hormuz share | 0.87 (METI via Argus: Middle East 94%, 93% of that via Hormuz) | ~0.67 (EIA via Dawn: 1.6 mb/d via Hormuz against ~2.4 mb/d imports, Q1 2025) | METI-based 0.87 used. The EIA figure may be a different period or basis. |
| South Korea Hormuz share | 0.68 (EIA via Dawn) | Middle East 69.9% (MEES); 70% (ministry) | 0.68 used (Oman crude does not pass Hormuz). |
| India Hormuz share | 39% (2024) | 40% (Nov–Dec 2025); ~50% (Jan–Feb 2026), all Kpler-based | 0.42 used for 2025. |
| India LNG Qatar/UAE share | Qatar 46% (Kpler) | Qatar+UAE 59% (S&P); West Asia incl. Oman 67–69% | 0.59 used. |
| India Suez trade share | 35% of foreign trade (ICRA 2024) | 30–35% of exports; ~20% of trade by value; 80% of trade with Europe | 0.35 used. |
| India fertiliser | Gulf 75% of urea imports 2024-25 (East Asia Forum) | >41% Middle East in 2025 (S&P); Oman alone ~46% (Nair) | Both given in the row. East Asia Forum says Saudi supplies do not transit Hormuz, but Saudi phosphate and urea ports (Ras Al-Khair, Jubail) are on the Gulf coast; check. |
| Taiwan Hormuz share | 62% of crude in 2025 (CSIS) | "less than 20%" (Taipei Times, Jun 2025); CPC's own Middle East share only 34.9% | 0.62 used (national Middle East share is 69.6%). |
| Taiwan stock days | 100 | >140 (minister); ~150 (Atlantic Council) | 140 used. |
| Thailand Hormuz share | 58% (Krungsri) | "roughly half"; other sources 51–70% | 0.55 used. |
| Thailand stock days | 60 (S&P, normal level) | 109 (April 2026, after emergency stockbuilding) | 60 used for 2025. |
| Pakistan Hormuz share | 70–80% (Express Tribune) | ~80% (OilPrice); up to 90% of oil and LNG (Arab News) | 0.75 used. |
| Pakistan stock days | 28 days overall (OGRA) | 11 days crude, 21–27 days fuels; 10–14 days (PIDE) | 20 used. |
| Bangladesh LNG Qatar/UAE share | 63% (Wood Mackenzie) | 72% (Kpler); >50% (Daily Star) | 0.63 used. |
| EU LNG volume 2025 | 146 bcm (ACER) | ~131 bcm (European Commission) | 146 used; Qatar share 8% in both. |
| EU crude suppliers 2025 | US 14.6%, Kazakhstan 12.8%, Norway 12.8% (Council) | US 15.1%, Norway 14.4%, Kazakhstan 12.7% (Eurostat, petroleum oils) | Different product scope. Iraq's individual share was not found. |
| UAE exports via Hormuz | ~1.1 mb/d domestic crude (IEA) | ~1.5 mb/d (3.1–3.3 mb/d exports minus 1.7–1.8 mb/d via ADCOP) | 1.5 used. |
| Kuwait crude via Hormuz | 1.33 mb/d crude (MEES, 2025) | 1.6 mb/d before the war (OilPrice) | MEES used; hormuz_exports = crude + products 2.41 mb/d. |
| Iraq Kirkuk–Ceyhan | 180–190 kb/d (Sep 2025 deal) | 120 kb/d restart in Nov 2026, target 500 kb/d; 750 kb/d named in Aug 2026 deal | 0.25 mb/d used as usable bypass capacity. Some Nov 2026 reports describe a "12-year" halt, which conflicts with the 2023 halt. |
| Saudi East–West pipeline | 5 mb/d nameplate, 7 mb/d converted (EIA) | "up to 3.5 mb/d" crude (Arab News analysis); Yanbu terminal ~4.5–5 mb/d (params.py) | 7.0 used as pipeline capacity; terminal limit noted. |
| Iran Goreh–Jask | 0.3 mb/d effective | 1 mb/d design; 0.35 mb/d test target | 0.3 used. |
| GDP vintages | IMF Oct 2025: Germany 5,014, Japan 4,280, India 4,125, UK 3,959 | Later IMF-based tables: Germany 5,116, Japan 4,453, UK 4,012, India 3,909, Korea 1,882, Taiwan 920 | Oct 2025 used throughout for consistency. Egypt (~430), Turkey (~1,640) and Bangladesh (456–511) also differ widely across aggregators. |
| Gulf share of seaborne urea | 35% (S&P Global) | 40% (Kpler); 21% of all urea trade (Rystad); 46% (Signal) | Range given; no single value adopted. Sulphur ~50% of seaborne trade (S&P); ammonia 15–24%. |
| US Hormuz share | ~0.5 mb/d, ~7% of US crude imports (EIA, 2024) | — | 0.07 used; only one source. |

## Gaps (NO DATA FOUND)

- Strategic stock days for Singapore and Egypt; IEA days-of-net-imports figures for Germany, Italy and Turkey individually (only a 120–135 day range for Germany, France and Italy).
- Country-level Suez/Red Sea trade shares for China, Japan, Korea, Germany, France, Italy, Turkey and Egypt. Only Asia–Europe (40%, BCG) and world (12% of trade, 22–30% of containers) values were found.
- Full-year 2025 LNG imports for Japan, Turkey, Germany, France, the UK, Kuwait and Singapore.
- A per-country table of 2025 Hormuz crude flows (the IEA 2026 Hormuz factsheet has one, but its rows did not come through in snippets).
- Bypass-pipeline or Hormuz figures for Qatar's liquids exports (only LNG is firm).

## Context for 2026 data

The Strait of Hormuz was largely closed from late February 2026, with partial reopening from April. All 2025 figures above are **pre-closure baselines**. Several sources quoted here report 2026 shifts (Qatar's share of China's LNG fell to ~14% in Jan–Jul 2026; India's Russian share rose above 50% in June 2026; Korea's Middle East share fell to 62.3% in H1 2026). Do not mix those with the 2025 columns.
