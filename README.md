# Sakan Cairo Rental Market Analysis

Exploratory analysis of the Cairo rental scrape for Sakan's 2027 expansion plan. The engagement
covers the Data Science Process framing, cleaning, outlier removal, district integration, feature
engineering, aggregation and visualisation. There is no predictive model here by design: the brief
asks for exploratory analysis only.

Prepared by Mariam Adel.

## What is in the folder

```
sakan_rental_analysis/
  data/
    cairo_rentals.csv            raw scrape, exactly as delivered
    district_info.csv            district reference table, exactly as delivered
    cairo_rentals_clean.csv      cleaned, merged and feature engineered output
  docs/
    analysis_questions.md        the client's question framework, as delivered
    cleaning_log.md              every removal and repair, with counts
    Sakan_Data_Story.pdf         the data story for the executive board
    build_data_story.py          script that builds the PDF from the analysis output
  notebooks/
    exploratory_analysis.ipynb   the full analysis, executed top to bottom
  outputs/
    charts/                      ten charts at print resolution
    interactive_map.html         interactive Plotly map of the districts
    analysis_results.json        every number quoted in the PDF
    map_basemap.png              the stitched OpenStreetMap basemap used by the map
```

## How to run it

```
pip install -r requirements.txt
jupyter notebook notebooks/exploratory_analysis.ipynb
```

Run the notebook from top to bottom. It reads from `data/`, writes the cleaned dataset back to
`data/`, writes the charts, the map and `analysis_results.json` to `outputs/`, and finishes in
about fifteen seconds. Paths are relative to the project root, and the notebook also works when
Jupyter is started inside `notebooks/`.

To rebuild the PDF after a rerun:

```
python docs/build_data_story.py
```

The map needs an internet connection the first time it is built, because it stitches OpenStreetMap
tiles into the HTML. If the tiles cannot be fetched the map still renders the districts on a plain
background and the rest of the notebook is unaffected.

## Data

`cairo_rentals.csv` holds 2,000 scraped listings covering 1 September 2025 to 31 August 2026.
`district_info.csv` holds population density, an average income index and a metro access flag for
26 districts. The raw file is left untouched; all repairs happen in the notebook and land in
`cairo_rentals_clean.csv`.

## What the analysis found

- 60 of the 2,000 rows were exact duplicates and 111 were statistical outliers, leaving 1,756
  listings, 87.8 percent of the scrape.
- Removing the tail drops the mean rent from 28,600 to 24,750 EGP a month while the median moves
  only from 22,000 to 22,500, which is how much the phantom listings were distorting the average.
- Zamalek is the most expensive district on both measures: 45,000 EGP median rent and 280 EGP per
  square metre.
- Floor area explains rent better than anything else in the data (r = 0.57), and the district income
  index explains price per square metre (r = 0.80).
- Furnished flats let at a 34 percent premium over unfurnished ones at the same median floor area.
- Rehab City and Madinaty are rising fastest, at around 11 percent a month, on small samples.
  Zamalek, Faisal, Dokki and Heliopolis are the steadiest risers at three to five percent a month.

## Environment

Python 3.10, pandas 2.3, numpy 2.2, matplotlib 3.10, seaborn 0.13, plotly 7.2.
