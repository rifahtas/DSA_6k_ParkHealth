# Park Access and Physical Well-Being in Wayne County

**Wayne State University | DSA 6000 — Data Science and Analytics | Group 4**

Tapashi Das · Sonya Golden · Ilija Jaksic · Rifah Tasniya · Angela Zaitouna


## Interactive Research Dashboard

**Website:** [View Interactive Research Dashboard](https://rifahtas.github.io/DSA_6k_ParkHealth/)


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
| U.S. Census Bureau American Community Survey (B19013, 2020–2024 five-year estimates) | Median household income |
| CDC PLACES | Adult physical inactivity estimates |
| U.S. Census Bureau geographic boundaries | Census tract and municipal mapping |

Park records are spatially assigned to census tracts. Income and health data are joined using geographic identifiers (GEOID). The integrated dataset contains 627 census tracts, of which 567 have comparable income and health information. Missing observations are retained without imputation.

Population-adjusted park availability is measured as recorded park facilities per 1,000 adults for descriptive comparisons. Primary regression models use raw park counts. Income groups use $53,986, the median of reported tract median household incomes. Tracts at or above this threshold are classified as high-income, and those below it as low-income. These are relative income groups within Wayne County, not official poverty classifications. These are relative income groups within Wayne County, not official poverty classifications.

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

Population adjustment substantially narrows the park availability gap, while mean adult physical inactivity is 16.22 percentage points higher in low-income tracts. Spatial regression found no statistically significant park association in either income group and no statistically significant difference between income groups (SAR total-impact difference p = .216). The original hypothesis was not supported.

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
| `requirements.txt` | Python dependencies and recorded versions |
| `Data_Integration.ipynb` | Geographic integration and validation |
| `Data_Visualization.ipynb` | Visualization development |
| `Wayne_County_Parks_Inactivity_Analysis.ipynb` | Statistical modeling and validation |
| `Physical_Activity_CDC_PLACES.ipynb` | Health data preparation |
| `Wayne_County_Income_Analysis.ipynb` | Income data preparation and analysis |
| `Wayne_County_Merged_Data.csv` | Integrated census tract dataset |
| `visualizations/` | Interactive figures, maps and static exports |
| `geographic_data/` | Geographic boundary files |
| `assets/` | Website branding assets |
| `.nojekyll` | Static GitHub Pages configuration |
| `.gitignore` | Excludes local caches, environments and obsolete backups from Git |
| `scripts/build_explorer.py`, `scripts/build_website.py` | Shared interactive visualization builders |
| Original and cleaned CSV/XLSX files | Research input datasets |


## Reproducing the Analysis

The repository includes the original inputs, prepared datasets,
integrated dataset, notebooks and visualization outputs.

### Environment

The local analysis environment uses Python 3.13.5.
Install the documented project dependencies:

```bash
python3 -m pip install -r requirements.txt
```

### Execution Order

1. Prepare the park, household income and physical inactivity
   datasets. The prepared park inventory is supplied as
   `wayne_county_parks_final.csv`.
2. Run `Data_Integration.ipynb` to integrate and validate
   the prepared datasets.
3. Run `Wayne_County_Parks_Inactivity_Analysis.ipynb`
   for statistical analysis and validation.
4. Run `Data_Visualization.ipynb` for visualization outputs.

The statistical and visualization notebooks can also use the
existing integrated dataset without repeating data preparation.

### Notebook Compatibility

- `Wayne_County_Income_Analysis.ipynb` includes Google Colab
  upload and download functionality.
- `Physical_Activity_CDC_PLACES.ipynb` expects
  `Wayne_County_CDC_Physical_Inactivity_2025.csv`.
  Supply a local copy of the original CDC CSV under that name
  when reproducing the health preparation workflow.
- Select an available Python kernel when running notebooks locally.

### Website

Open `index.html` to view the research presentation.
Interactive charts and maps may require an internet connection
for external JavaScript libraries.

The scripts in `scripts/` regenerate interactive visualization
assets. The final website layout and statistical presentation
are maintained separately.

## Technologies

Python, Pandas, NumPy, SciPy, GeoPandas, Shapely, Matplotlib, Plotly, Folium, Google Colab, Jupyter Notebook, VS Code, Git, GitHub, HTML, CSS and JavaScript.

## Data Sources and References

- [SEMCOG — ParkFinder](https://maps.semcog.org/parkfinder/) — Park and recreational facility inventory (2023).
- [U.S. Census Bureau — ACS B19013](https://data.census.gov/table/ACSDT5Y2024.B19013?g=050XX00US26163%241400000) — Median household income, Wayne County census tracts (2020–2024 five-year estimates).
- [CDC PLACES — Census Tract Data](https://data.cdc.gov/500-Cities-Places/PLACES-Local-Data-for-Better-Health-Census-Tract-D/cwsq-ngmh/data_preview) — Adult physical inactivity, 2025 release (2023 estimates).
- [U.S. Census Bureau — Michigan census tracts](https://www2.census.gov/geo/tiger/TIGER2024/TRACT/tl_2024_26_tract.zip) — 2024 TIGER/Line Shapefiles.
- [U.S. Census Bureau — Michigan county subdivisions](https://www2.census.gov/geo/tiger/TIGER2024/COUSUB/tl_2024_26_cousub.zip) — 2024 TIGER/Line Shapefiles.
- [U.S. Census Bureau — U.S. county boundaries](https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_county_500k.zip) — 2024 Cartographic Boundary Files (1:500,000).

---

Academic group research project · Wayne State University · DSA 6000
