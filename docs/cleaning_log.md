# Cleaning log

Every count below is produced by `notebooks/exploratory_analysis.ipynb` and printed in its output.
Nothing here is estimated.

## Starting point

2,000 rows and 9 columns, covering listings posted between 1 September 2025 and 31 August 2026.
48 distinct district strings for 26 real districts. 19 rows without a district, 40 without
coordinates, 21 without a date.

## Step by step

| Step | What was done | Rows affected | Why |
| --- | --- | --- | --- |
| 1 | Read every column as text | 2,000 | Type inference would have turned `172 m2` into a silent NaN and hidden the repair work |
| 2 | District names standardised to the 26 reference districts | 97 repaired | 48 spellings collapse to 26: case variants, `Madi`, `6 October`, `El Sheikh Zayed`, `Mohandessin` |
| 3 | Size parsed to a number, unit suffixes stripped | 99 | Values like `172 m2`, `130 sqm`, `108 m2 ` |
| 4 | Rent parsed to a number, separators and units stripped | 60 | Values like `10,000`, `27500 EGP`, `29000EGP` |
| 5 | Negative sizes blanked | 30 | A floor area cannot be negative; these are entry errors, not absences |
| 6 | Rent at or below zero blanked | 6 | Same reasoning |
| 7 | Furnishing collapsed to three states | 2,000 (labels only) | 12 spellings for Unfurnished, Semi-Furnished and Furnished |
| 8 | Dates parsed day first, mixed ISO and slash formats | 1,979 parsed, 21 blank | Egyptian listings are day first; 398 values use the slash format |
| 9 | Exact duplicate rows dropped, first kept | 60 removed | Identical in all nine columns, 3.0 percent of the file |
| 10 | Missing districts filled from the nearest district centroid | 19 filled | A row with a rent, a size and a date is worth keeping if it can be placed |
| 11 | Rows still missing district, size, rent or date dropped | 26 dropped | Nothing to analyse without them |
| 12 | Rent outside the log scale IQR fence removed | 29 removed | Fence 4,423 to 104,911 EGP, catches the 1 EGP and 1,000,000 EGP phantoms without cutting real stock |
| 13 | Size outside the log scale IQR fence removed | 89 removed | Fence 65 to 345 sqm, catches the 22,300 sqm entry and the sub 65 sqm entries |
| 14 | Rows outside both fences | 7 removed twice, counted once | |

Final dataset: 1,756 rows, 87.8 percent of the original scrape.

## What it changed

| Measure | Raw scrape | Cleaned |
| --- | --- | --- |
| Median rent | 22,000 EGP | 22,500 EGP |
| Mean rent | 28,600 EGP | 24,750 EGP |
| Median floor area | 154 sqm | 154 sqm |

The median barely moves and the mean falls by 13 percent. That is the expected signature of removing
a small number of extreme values rather than a broad slice of the market.

## Deliberate decisions

Near duplicates on a business key of district, size, rooms, furnishing, rent and date were counted
and kept. Two separate flats in the same building can share every attribute, and the count is
reported in the notebook so the reader can see the size of that risk.

The 40 listings without coordinates were kept for the tabular analysis and excluded from the map,
which is the only part of the work that needs geography.
