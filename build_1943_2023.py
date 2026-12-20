"""Extend the 1943-2017 series with final NNDSS annual counts for 2018-2023.

Inputs
  Event_1943_2017_wide.xlsx          original series (left unchanged)
  wonder/nndss_annual_2017_2023.csv  CDC WONDER NNDSS Annual Summary Data, final counts
  wonder/crosswalk.csv               WONDER condition name -> original row name

Outputs
  Event_1943_2023_long.csv / .xlsx   Condition, Year, Cases, Source, Recoded
  Event_1943_2023_wide.csv / .xlsx   one row per condition, one column per year
  wonder/overlap_2017.csv            original 2017 vs WONDER 2017, for each mapped row

Zeros in the original series that stand for "not reported" are set to blank.
A zero (or run of zeros) is blanked when the nearest five non-zero years on
each available side average 20 or more cases. WONDER zeros are never recoded.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
NEW_YEARS = list(range(2018, 2024))
ORIGINAL = "original"
WONDER = "CDC WONDER NNDSS annual summary (final)"
MIN_MEAN = 20
SIDE_N = 5

wide = pd.read_excel(ROOT / "Event_1943_2017_wide.xlsx").set_index("EVENT(EVENT)")
wide.index.name = "Condition"
wide.columns = [int(c) for c in wide.columns]
# One cell holds truncated text (Syphilis 1989, "44,54"); the long file has it blank.
wide = wide.apply(pd.to_numeric, errors="coerce")

wonder = pd.read_csv(ROOT / "wonder" / "nndss_annual_2017_2023.csv")
xwalk = pd.read_csv(ROOT / "wonder" / "crosswalk.csv")

missing = set(xwalk.repo_condition) - set(wide.index)
assert not missing, f"crosswalk names not in repo: {missing}"

# Internal consistency checks on the transcribed WONDER table.
w = wonder.pivot(index="Condition", columns="Year", values="Cases")
checks = {
    "Botulism, Total": ["Botulism, Foodborne", "Botulism, Infant", "Botulism, Other (wound & unspecified)"],
    "Babesiosis, Total": ["Babesiosis, Confirmed", "Babesiosis, Probable"],
    "Lyme disease, Total": ["Lyme disease, Confirmed", "Lyme disease, Probable"],
    "Cryptosporidiosis, Total": ["Cryptosporidiosis, Confirmed", "Cryptosporidiosis, Probable"],
    "Q fever, Total": ["Q fever, Acute", "Q fever, Chronic"],
    "Measles, Total": ["Measles, Indigenous", "Measles, Imported"],
}
for total, parts in checks.items():
    diff = (w.loc[parts].sum() - w.loc[total]).abs().max()
    assert diff == 0, f"{total} does not equal the sum of its parts"

mapped = wonder.merge(xwalk, left_on="Condition", right_on="wonder_condition")
add = mapped.groupby(["repo_condition", "Year"]).Cases.sum().unstack()

# Original 2017 vs WONDER 2017, so the seam between sources is visible.
overlap = pd.DataFrame({"original_2017": wide.loc[add.index, 2017], "wonder_2017": add[2017]})
overlap["difference"] = overlap.wonder_2017 - overlap.original_2017
overlap.index.name = "Condition"
overlap.to_csv(ROOT / "wonder" / "overlap_2017.csv")

full = wide.reindex(columns=list(wide.columns) + NEW_YEARS)
full.loc[add.index, NEW_YEARS] = add[NEW_YEARS].values
source = pd.DataFrame(ORIGINAL, index=full.index, columns=full.columns)
source.loc[add.index, NEW_YEARS] = WONDER
source[full.isna()] = ""

recoded = pd.DataFrame(False, index=full.index, columns=full.columns)
for cond, row in full.iterrows():
    vals = row.values.astype(float)
    years = list(row.index)
    i = 0
    while i < len(vals):
        if vals[i] == 0 and source.loc[cond, years[i]] == ORIGINAL:
            j = i
            while j + 1 < len(vals) and vals[j + 1] == 0 and source.loc[cond, years[j + 1]] == ORIGINAL:
                j += 1
            before = [v for v in vals[:i][::-1] if not np.isnan(v) and v > 0][:SIDE_N]
            after = [v for v in vals[j + 1:] if not np.isnan(v) and v > 0][:SIDE_N]
            sides = [np.mean(s) for s in (before, after) if s]
            if sides and min(sides) >= MIN_MEAN:
                for k in range(i, j + 1):
                    recoded.loc[cond, years[k]] = True
            i = j + 1
        else:
            i += 1

full[recoded] = np.nan
source[recoded] = ""

long = full.stack(future_stack=True).rename("Cases").reset_index()
long.columns = ["Condition", "Year", "Cases"]
long["Source"] = source.stack(future_stack=True).values
long["Recoded"] = recoded.stack(future_stack=True).values
long["Cases"] = long.Cases.astype("Int64")

wide_out = full.astype("Int64")
long.to_csv(ROOT / "Event_1943_2023_long.csv", index=False)
wide_out.to_csv(ROOT / "Event_1943_2023_wide.csv")
long.to_excel(ROOT / "Event_1943_2023_long.xlsx", index=False)
wide_out.to_excel(ROOT / "Event_1943_2023_wide.xlsx")

print(f"rows extended: {len(add)}; zeros blanked: {int(recoded.values.sum())}")
