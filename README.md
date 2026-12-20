# US_disease
Annual US case counts of notifiable diseases, 1943–2023.

## Files
- `Event_1943_2017_long.xlsx`, `Event_1943_2017_wide.xlsx`: original 1943–2017 series, unchanged.
- `Event_1943_2023_long.csv` / `.xlsx`: Condition, Year, Cases, Source, Recoded.
- `Event_1943_2023_wide.csv` / `.xlsx`: one row per condition, one column per year.
- `build_1943_2023.py`: builds the 1943–2023 files from the original series and `wonder/`.
- `wonder/nndss_annual_2017_2023.csv`: final national counts from CDC WONDER, NNDSS Annual Summary Data 2016–2023.
- `wonder/crosswalk.csv`: WONDER condition names mapped to the original row names.
- `wonder/overlap_2017.csv`: 2017 in the original series vs. 2017 in WONDER.

## 2018–2023
Counts for 2018–2023 come from the CDC WONDER NNDSS Annual Summary query (https://wonder.cdc.gov/nndss-annual-summary.html), pulled Dec 2026. They are finalized counts for US residents and exclude territories. The original series stays as is through 2017.

As of Dec 2026, 2023 is the latest finalized year. The newest annual tables on CDC Stacks (https://stacks.cdc.gov/cbrowse?pid=cdc%3A49375) are for 2023, and WONDER covers 2016–2023. The weekly NNDSS data on data.cdc.gov has provisional totals for 2024 and later, but these aren't included here. To add a year once CDC finalizes it, append it to `wonder/nndss_annual_2017_2023.csv` and rerun `build_1943_2023.py`.

The 2017 numbers don't match exactly between the two sources. Most conditions are within a few percent. WONDER is 18–63% lower for Lyme, spotted fever rickettsiosis, STEC and leptospirosis, and 35% higher for animal rabies. See `wonder/overlap_2017.csv`.

Mapping notes:
- California serogroup = La Crosse + Jamestown Canyon, neuroinvasive.
- Dengue = dengue + severe dengue.
- Syphilis = primary and secondary. The original row matches published P&S counts.
- Salmonellosis excludes typhoid and paratyphoid from 2018 on. Typhoid fever is reported as Salmonella Typhi infection from 2019 on.
- Lyme disease: the surveillance case definition changed in 2022.
- Zika virus = Zika virus disease, congenital + non-congenital.

## Zeros
The original series codes years when a condition wasn't reported as 0. In the 1943–2023 files those zeros are blank, with `Recoded = TRUE` in the long file. A zero is blanked when the nearest five nonzero years on each side average 20 or more cases. Zeros in the WONDER years are left as reported.

Syphilis 1989 is blank. That cell held truncated text ("44,54") in the original wide file.
