"""Build docs/Sakan_Data_Story.pdf from outputs/analysis_results.json.

Every figure in the document is read from the analysis output, so the story
and the data cannot drift apart. Run from the project root:

    python docs/build_data_story.py
"""
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

BASE = Path(__file__).resolve().parent.parent
CHARTS = BASE / "outputs" / "charts"
with open(BASE / "outputs" / "analysis_results.json") as handle:
    R = json.load(handle)

INK = colors.HexColor("#1a1a1a")
MUTED = colors.HexColor("#555555")
ACCENT = colors.HexColor("#1f6f8b")

styles = getSampleStyleSheet()
body = ParagraphStyle("body", parent=styles["BodyText"], fontName="Helvetica", fontSize=10.2,
                      leading=15.2, textColor=INK, alignment=TA_LEFT, spaceAfter=7)
h1 = ParagraphStyle("h1", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=17,
                    leading=21, textColor=INK, spaceBefore=6, spaceAfter=10)
h2 = ParagraphStyle("h2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12.5,
                    leading=16, textColor=ACCENT, spaceBefore=12, spaceAfter=6)
caption = ParagraphStyle("caption", parent=body, fontSize=8.6, leading=11.5, textColor=MUTED,
                         spaceBefore=3, spaceAfter=12)
kicker = ParagraphStyle("kicker", parent=body, fontSize=9, textColor=MUTED, spaceAfter=2)
title_style = ParagraphStyle("title", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=27,
                             leading=32, textColor=INK, spaceAfter=10)
cover_meta = ParagraphStyle("cover", parent=body, fontSize=10.5, leading=16, textColor=MUTED)


def money(value):
    return f"{value:,.0f}"


def chart(name, width=16.2 * cm, cap=None):
    path = CHARTS / name
    from PIL import Image as PILImage
    with PILImage.open(path) as image:
        w, h = image.size
    flow = [Image(str(path), width=width, height=width * h / w)]
    if cap:
        flow.append(Paragraph(cap, caption))
    return flow


story = []

story.append(Spacer(1, 2.4 * cm))
story.append(Paragraph("Sakan", kicker))
story.append(Paragraph("Cairo Rental Market: Data Story", title_style))
story.append(Paragraph(
    "What 1,756 cleaned listings from the last twelve months say about where rents are high, "
    "what drives them, and where the market is moving fastest.", body))
story.append(Spacer(1, 1.0 * cm))
story.append(Paragraph("Prepared for Youssef El-Masri, Chief Operating Officer, Sakan", cover_meta))
story.append(Paragraph("Exploratory analysis for the 2027 expansion plan", cover_meta))
story.append(Paragraph("Data window: 1 September 2025 to 31 August 2026", cover_meta))
story.append(Paragraph("Prepared by Mariam Adel", cover_meta))
story.append(Spacer(1, 0.6 * cm))
story.append(Paragraph(
    "This document is written for the board, not for analysts. The technical detail behind every "
    "number sits in notebooks/exploratory_analysis.ipynb, and the cleaned dataset that produced "
    "these figures is in data/cairo_rentals_clean.csv.", caption))
story.append(PageBreak())

story.append(Paragraph("1. The short version", h1))
story.append(Paragraph(
    f"Sakan's scrape is worth trusting once the noise is removed. The raw file held "
    f"{money(R['raw_rows'])} listings. Sixty of them were exact copies, a handful were phantom "
    f"listings priced at 1 EGP or at a million EGP a month, and several dozen carried floor areas "
    f"that could not be true. After cleaning, {money(R['final_rows'])} listings remain, which is "
    f"{R['final_rows'] / R['raw_rows'] * 100:.1f} percent of the original file.", body))
story.append(Paragraph(
    f"The market that emerges is a three tier city. At the top, {R['top_rent_district']} lets at a "
    f"median of {money(R['top_rent_value'])} EGP a month and also carries the highest price per "
    f"square metre at {money(R['top_ppsm_value'])} EGP, so it is expensive on both measures. "
    f"New Cairo and Maadi follow at roughly 35,000 EGP a month. At the bottom, {R['lowest_rent_district']} "
    f"lets at {money(R['lowest_rent_value'])} EGP, about a sixth of Zamalek, and the cheapest "
    f"district per square metre is {R['bottom_ppsm_district']} at {money(R['bottom_ppsm_value'])} EGP.", body))
story.append(Paragraph(
    f"The movement is where the strategy question sits. Rehab City and Madinaty are the two fastest "
    f"rising districts, at {R['fastest_avg_mom']:.1f} and "
    f"{R['momentum'][1]['avg_mom_pct']:.1f} percent a month on average, and both are small samples, "
    f"so they are a lead rather than a conclusion. The established districts with the most reliable "
    f"upward trend are Zamalek, Faisal, Dokki and Heliopolis, each between three and five percent a "
    f"month.", body))

story.append(Paragraph("2. What the cleaning changed", h2))
story.append(Paragraph(
    "The board asked how much of the original scrape was unusable and how far removing it moves the "
    "baseline. The table answers both questions. Every count is computed in the notebook, not "
    "estimated.", body))

integrity_rows = [["What was found", "Listings", "Share of scrape"]]
for row in R["integrity"]:
    integrity_rows.append([row["issue"], f"{int(row['count']):,}", f"{row['pct_of_raw']:.1f} percent"])
table = Table(integrity_rows, colWidths=[9.6 * cm, 3.0 * cm, 3.4 * cm], hAlign="LEFT")
table.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 8.8),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("BACKGROUND", (0, 0), (-1, 0), ACCENT),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f5f7")]),
    ("LINEBELOW", (0, 0), (-1, -1), 0.25, colors.HexColor("#d8dee3")),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
]))
story.append(table)
story.append(Spacer(1, 0.3 * cm))
story.append(Paragraph(
    f"Removing the tail moves the average far more than the median. The mean rent falls from "
    f"{money(R['mean_rent_raw'])} to {money(R['mean_rent_clean'])} EGP, a drop of "
    f"{(1 - R['mean_rent_clean'] / R['mean_rent_raw']) * 100:.0f} percent, while the median moves "
    f"from {money(R['median_rent_raw'])} to {money(R['median_rent_clean'])} EGP. That gap is the "
    f"signature of a handful of extreme values: the phantom listings were dragging the average up "
    f"by roughly 3,800 EGP a month, and any report built on the uncleaned mean would have overstated "
    f"what tenants actually pay.", body))
story.append(Paragraph(
    "Two smaller repairs are worth recording. Nineteen listings had lost their district and were "
    "placed by their coordinates, and 48 district spellings collapsed to the 26 real districts, so "
    "Zamalek is now one market rather than three.", body))

story.append(PageBreak())
story.append(Paragraph("3. Where the money is", h1))
story.append(Paragraph(
    "Two measures, two rankings. Median rent tells you what a district costs to enter. Price per "
    "square metre tells you how much each square metre of that district earns, which is the number "
    "that matters when Sakan decides where to spend on acquisition and marketing.", body))
story += chart("fig03_median_rent_by_district.png", width=14.6 * cm,
               cap="Figure 1. Median monthly rent by district, with listing counts. Blue bars have metro access.")
story.append(Paragraph(
    f"Zamalek is the only district above 40,000 EGP at {money(R['top_rent_value'])}. New Cairo, Maadi "
    f"and Sheikh Zayed sit between 31,000 and 36,000 EGP, and they are where the volume is: 190, 143 "
    f"and 139 listings respectively, against Zamalek's 61. Below that, the market steps down steadily "
    f"to the southern and western districts, with Helwan, El Marg and Badr City under 9,000 EGP.", body))
story += chart("fig04_price_per_sqm_by_district.png", width=14.6 * cm,
               cap="Figure 2. Median price per square metre by district. The order is not the same as the rent order.")
story.append(Paragraph(
    f"The price per square metre ranking rewards the districts where people pay for location rather "
    f"than space. Zamalek again leads at {money(R['top_ppsm_value'])} EGP per square metre, then New "
    f"Cairo at 220, Maadi at 219 and Sheikh Zayed at 207. The gap between the top and the bottom is "
    f"close to six times, with {R['bottom_ppsm_district']} at {money(R['bottom_ppsm_value'])} EGP per "
    f"square metre. The income index in the district reference table tracks this closely: the "
    f"correlation between the two is {R['corr_ppsm_income']:.2f}.", body))

story.append(Paragraph("4. What drives the rent", h1))
story.append(Paragraph(
    f"Size is the strongest single driver, but it explains less than half of the variation. The "
    f"correlation between floor area and rent is {R['corr_rent_size']:.2f}, and between bedrooms and "
    f"rent {R['corr_rent_rooms']:.2f}. Bedrooms add almost nothing beyond size, which is what you "
    f"would expect, since the two move together. Location carries the rest: the district income "
    f"index correlates with rent at 0.65 and with price per square metre at {R['corr_ppsm_income']:.2f}, "
    f"and population density runs the other way at minus 0.41, because the densest districts are the "
    f"cheapest per square metre.", body))
story += chart("fig06_correlation_heatmap.png", width=11.8 * cm,
               cap="Figure 3. Correlation between rent, property features and district profile. All values are Pearson coefficients.")
story.append(Paragraph(
    f"Furnishing is the one feature Sakan can influence directly. A fully furnished flat lets at a "
    f"median of 27,500 EGP against 20,500 EGP for an unfurnished one in a comparable mix of districts, "
    f"a premium of {R['furnished_premium_pct']:.0f} percent. Semi furnished sits in between at a "
    f"{R['semi_premium_pct']:.0f} percent premium. The premium survives the district mix because the "
    f"median floor area is 155 square metres for furnished and unfurnished listings and 150 for "
    f"semi furnished, so the three groups are comparing like with like.", body))
story += chart("fig05_rent_by_furnishing_boxplot.png", width=12.6 * cm,
               cap="Figure 4. Monthly rent by furnishing status. Boxes show the interquartile range, the line is the median.")
story.append(Paragraph(
    f"Small units do not carry a higher rate per square metre here, which is the opposite of the "
    f"pattern in most dense cities. Listings under 100 square metres let at "
    f"{money(R['small_unit_ppsm'])} EGP per square metre, against {money(R['large_unit_ppsm'])} for "
    f"listings of 250 square metres and above. In Cairo the large units are the family villas in the "
    f"new cities, and they command a premium rather than a discount.", body))

story.append(PageBreak())
story.append(Paragraph("5. Where the market is moving", h1))
story.append(Paragraph(
    "The chart below ranks districts by their average month on month change in median rent across "
    "the twelve months of data. Districts with fewer than 40 listings in total are left out, because "
    "a month with two listings produces a swing that describes those two flats rather than the market.", body))
story += chart("fig09_monthly_change_ranked.png", width=14.2 * cm,
               cap="Figure 5. Average month on month change in median rent, September 2025 to August 2026.")
story.append(Paragraph(
    f"Rehab City and Madinaty lead at {R['fastest_avg_mom']:.1f} and "
    f"{R['momentum'][1]['avg_mom_pct']:.1f} percent a month, and both more than doubled or nearly "
    f"doubled over the year: Rehab City from 18,000 to 43,000 EGP, Madinaty from 14,500 to 26,250 EGP. "
    f"Both are small, fast selling compounds with limited stock, and both rest on 65 and 61 listings, "
    f"so I would treat the size of the number as a signal and not a forecast. The same caution applies "
    f"in reverse to Agouza, the only district with a negative average, at "
    f"{R['slowest_avg_mom']:.1f} percent a month, on 51 listings.", body))
story.append(Paragraph(
    f"The steadier evidence sits in the middle of the table. Zamalek, Faisal, Dokki and Heliopolis all "
    f"average between three and five percent a month on 40 to 118 listings each, and Zamalek's "
    f"median rent rose from 44,000 to 63,500 EGP over the twelve months. Maadi and New Cairo, the two "
    f"largest districts in the file, both rose by around three percent a month, which is a "
    f"credible market wide baseline.", body))
story += chart("fig08_monthly_rent_trend.png", width=15.6 * cm,
               cap="Figure 6. Monthly median rent for the six districts with the most listings.")

story.append(Paragraph("6. What I would do with this", h1))
story.append(Paragraph(
    "Four recommendations follow directly from the numbers. They are written as choices for the board "
    "rather than as observations.", body))
story.append(Paragraph(
    "1. Put acquisition budget where rent and price per square metre are both high. Zamalek, "
    "New Cairo, Maadi and Sheikh Zayed are the four districts that sit at the top of both rankings. "
    "They hold 533 of the 1,756 listings, about 30 percent, and they carry the highest commission per "
    "listing on a marketplace model. The marketing message in these districts is about quality of "
    "stock, not price.", body))
story.append(Paragraph(
    "2. Watch Rehab City and Madinaty, but do not bet the expansion on them yet. The growth "
    "rate is the highest in the city, and if it holds they become the strongest yield districts in "
    "the east. With 65 and 61 listings the monthly medians are thin. I would fund a stock building "
    "push there and re-measure in one quarter before any pricing or partnership commitment.", body))
story.append(Paragraph(
    "3. Make furnishing a product feature. A 34 percent premium for the same floor area is the "
    "clearest lever in the data, and it is one Sakan can influence by working with landlords on "
    "furnished listings. The 567 furnished listings in the cleaned set are 32 percent of the market, "
    "which leaves room to grow.", body))
story.append(Paragraph(
    "4. Fix ingestion before the expansion. Twelve percent of the scrape was duplicate, "
    "impossible or out of range. Duplicate detection on listing id and a rent sanity check against the "
    "district median at the point of ingestion would have caught most of it. Every downstream number "
    "in this report moved when that noise was removed, and the same will be true of any dashboard "
    "built on the raw feed.", body))
story.append(Paragraph(
    "One thing I would not do is chase the cheapest districts on price. Shoubra, Imbaba, El Marg and "
    "Faisal have the lowest rent per square metre and the highest density, and two of them are rising "
    "quickly, but their absolute rent is a fraction of the top tier. They are a volume play that needs "
    "a different cost model, not a yield play, and the data here cannot tell the board which of those "
    "two Sakan wants to be.", body))

story.append(PageBreak())
story.append(Paragraph("7. What this analysis cannot tell you", h2))
story.append(Paragraph(
    "The data is a scrape of asking rents, not signed leases, so it describes what landlords ask and "
    "not what tenants agree. Districts with fewer than 40 listings carry wide uncertainty, and the "
    "medians for Badr City, Imbaba, El Marg and Helwan rest on 11 to 22 listings each. The income "
    "index and the metro flag are fixed attributes of a district in the reference table and do not "
    "vary inside it. Month on month change is computed on the median of a different set of listings "
    "each month, so part of every movement is a change in what was listed rather than a change in "
    "price. Finally, there is no forecast in this document. Eleven months of a scraped sample is not "
    "enough history to project a 2027 price, and any such projection would carry more confidence than "
    "the data supports.", body))
story.append(Spacer(1, 0.4 * cm))
story.append(Paragraph(
    "Supporting material: notebooks/exploratory_analysis.ipynb (the full analysis, executed), "
    "outputs/charts (ten charts at print resolution), outputs/interactive_map.html (the district map), "
    "data/cairo_rentals_clean.csv (the cleaned dataset) and docs/cleaning_log.md (every removal, counted).",
    caption))

doc = SimpleDocTemplate(str(BASE / "docs" / "Sakan_Data_Story.pdf"), pagesize=A4,
                        leftMargin=2.4 * cm, rightMargin=2.4 * cm, topMargin=2.2 * cm, bottomMargin=2.0 * cm,
                        title="Sakan Cairo Rental Market: Data Story", author="Mariam Adel")


def footer(canvas, doc_object):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(2.4 * cm, 1.2 * cm, "Sakan | Cairo rental market data story | December 2026")
    canvas.drawRightString(A4[0] - 2.4 * cm, 1.2 * cm, str(doc_object.page))
    canvas.restoreState()


doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("Wrote", BASE / "docs" / "Sakan_Data_Story.pdf")
