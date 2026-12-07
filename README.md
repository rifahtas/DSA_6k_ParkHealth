# Park Access and Physical Well-Being in Wayne County

**Wayne State University | DSA 6000 — Data Science and Analytics | Group 4**

Tapashi Das · Sonya Golden · Ilija Jaksic · Rifah Tasniya · Angela Zaitouna


## Interactive Research Dashboard

**Website:** [View Interactive Research Dashboard](https://rifahtas.github.io/DSA_6k_ParkHealth/)

<!-- Website URL placeholder: replace with the published GitHub Pages link. -->

## Project Overview

This project investigates geographic and socioeconomic patterns in park availability and adult physical inactivity across census tracts in Wayne County, Michigan. The study integrates recreational facility records, household income estimates and public health data to explore differences across income groups.

### Research Question

How does the relationship between park availability and adult physical inactivity differ between high- and low-income census tracts in Wayne County, Michigan?

### Research Hypothesis

Greater park availability is associated with lower adult physical inactivity, with a stronger association in high-income census tracts.

## Data and Analytical Approach

| Data source | Purpose |
| --- | --- |
| Park and recreational facility inventory | Recorded park availability |
| U.S. Census Bureau American Community Survey (B19013) | Median household income |
| CDC PLACES | Adult physical inactivity estimates |
| U.S. Census Bureau geographic boundaries | Census tract and municipal mapping |

Park records are spatially assigned to census tracts. Income and health data are joined using geographic identifiers (GEOID). The integrated dataset contains 627 census tracts, of which 567 have comparable income and health information. Missing observations are retained without imputation.

Population-adjusted park availability is measured as recorded park facilities per 1,000 adults. Income groups are defined relative to the study-area median household income threshold of $53,986.

```mermaid
flowchart LR
  P[Park inventory] --> J[Spatial integration and GEOID joins]
  A[ACS income] --> J
  C[CDC PLACES] --> J
  J --> M[627 integrated tracts]
  M --> S[567 comparable tracts]
  M --> E[60 excluded from comparisons]
  S --> V[Charts and statistical analysis]
  M --> G[Geographic explorer]
```

## Research Findings

Preliminary descriptive findings indicate that population adjustment substantially narrows the difference in recorded park availability between income groups, while differences in adult physical inactivity persist. Final statistical interpretation and hypothesis evaluation will be incorporated after the team's analysis is complete.

Recorded park availability does not necessarily measure public accessibility, park quality or utilization. The observational analysis does not establish causation.

## Team Contributions

| Team member | Research contribution |
| --- | --- |
| Tapashi Das | Collected and prepared public health data, establishing the physical inactivity measure used to assess health disparities across census tracts. |
| Sonya Golden | Collected and refined the park inventory, establishing the geographic foundation for assessing recreational resource availability across Wayne County. |
| Ilija Jaksic | Conducted exploratory and statistical analysis to evaluate relationships between park availability, household income and physical inactivity, supporting interpretation of the research hypothesis. |
| Rifah Tasniya | Integrated and validated the geographic datasets and developed visualizations and an interactive dashboard to communicate relationships and geographic patterns. |
| Angela Zaitouna | Collected and prepared household income data, establishing the socioeconomic classification necessary to compare recreational availability and health outcomes across income groups. |

Shared responsibilities include research development, discussion, interpretation and presentation.

## Repository Structure

| File or directory | Description |
| --- | --- |
| `index.html` | Interactive research dashboard |
| `statistical_results.html` | Statistical results section |
| `Data_Integration.ipynb` | Geographic integration and validation |
| `Data_Visualization.ipynb` | Visualization development |
| `Physical_Activity_CDC_PLACES.ipynb` | Health data preparation |
| `Wayne_County_Income_Analysis.ipynb` | Income data preparation and analysis |
| `Wayne_County_Merged_Data.csv` | Integrated census tract dataset |
| `visualizations/` | Interactive figures, maps and static exports |
| `geographic_data/` | Geographic boundary files |
| `assets/` | Website branding assets (official logo pending) |
| `.gitignore` | Excludes local caches, environments and obsolete backups from Git |
| `scripts/build_explorer.py`, `scripts/build_website.py` | Shared interactive visualization builders |
| Original and cleaned CSV/XLSX files | Research input datasets |

## Visualization Outputs

The visualization notebook documents the comparative charts and geographic maps. The geographic explorer includes a Michigan overview and four Wayne County measurement layers. Static exports of all five views are stored in the visualizations folder for reference and printing.

## Technologies

Python, Pandas, NumPy, GeoPandas, Shapely, Matplotlib, Plotly, Folium, Google Colab, Jupyter Notebook, VS Code, Git, GitHub, HTML, CSS and JavaScript.

## Data Sources and References

- [U.S. Census Bureau — American Community Survey](https://data.census.gov/)
- [CDC PLACES](https://www.cdc.gov/places/)
- [U.S. Census Bureau — TIGER/Line Shapefiles](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html)
- [U.S. Census Bureau — Cartographic Boundary Files](https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.html)
- Park inventory: `park_poly_2023_view_6989417892631932713.xlsx` (original publisher citation pending confirmation).

---

Academic group research project · Wayne State University · DSA 6000
