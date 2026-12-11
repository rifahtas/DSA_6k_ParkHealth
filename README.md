<br>

<h1 align="center">Park Access and Physical Well-Being in Wayne County</h1>




<p align="center">
  <strong>Wayne State University</strong><br>
  DSA 6000 — Data Science and Analytics<br>
  Fall 2026 · Group 4
</p>

<p align="center">
  Tapashi Das · Sonya Golden · Ilija Jaksic · Rifah Tasniya · Angela Zaitouna
</p>

<p align="center">
  <strong><a href="https://rifahtas.github.io/DSA_6k_ParkHealth/">Interactive Research Dashboard</a></strong>
  &nbsp;|&nbsp;
  <strong><a href="https://rifahtas.github.io/DSA_6k_ParkHealth/static.html">Static Research Presentation</a></strong>
</p>

---

<details>
<summary><strong>Contents</strong></summary>

- [Project Overview](#project-overview)
- [Data and Analytical Approach](#data-and-analytical-approach)
- [Research Findings](#research-findings)
  - [Research Limitations](#research-limitations)
- [Team Contributions](#team-contributions)
- [Repository Structure](#repository-structure)
- [Reproducing the Analysis](#reproducing-the-analysis)
- [Technologies](#technologies)
- [Data Sources and References](#data-sources-and-references)

</details>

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

Population-adjusted park availability is measured as recorded park facilities per 1,000 adults for descriptive comparisons. Primary regression models use raw park counts. Income groups use $53,986, the median of reported tract median household incomes. Tracts at or above this threshold are classified as high-income, and those below it as low-income. These are relative income groups within Wayne County, not official poverty classifications.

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

### Dataset Summary

| Dataset characteristic | Value |
| --- | ---: |
| Integrated census tracts | 627 |
| Recorded park facilities | 973 |
| Comparable census tracts | 567 |
| High-income tracts | 284 |
| Low-income tracts | 283 |
| Excluded from comparative analysis | 60 |
| Analytical coverage | 90.4% |

## Research Findings

Population adjustment substantially narrows the park availability gap, while mean adult physical inactivity is 16.22 percentage points higher in low-income tracts. Spatial regression found no statistically significant park association in either income group and no statistically significant difference between income groups (SAR total-impact difference p = .216). The original hypothesis was not supported.

### Research Limitations

- Recorded park counts do not directly measure accessibility, acreage, quality, amenities or utilization.
- Some recorded facilities may have restricted public access.
- Census tract boundaries do not capture access to parks in neighboring tracts.
- Sixty tracts lacked income information; 44 also lacked physical inactivity estimates.
- Datasets represent different reporting periods, and CDC PLACES estimates are model-based.
- Income classifications are relative to the study area rather than official poverty thresholds.
- Cross-sectional, tract-level analysis cannot establish causation or individual-level behavior.
- Unmeasured socioeconomic, environmental and behavioral factors may influence physical inactivity.

Future research could incorporate verified public accessibility, park quality, walking-network distances, transportation barriers and longitudinal health outcomes.

## Team Contributions

| Team member | Research contribution |
| --- | --- |
| Tapashi Das | Collected and prepared public health data, establishing the physical inactivity measure used to assess health disparities across census tracts. |
| Sonya Golden | Collected and refined the park inventory, establishing the geographic foundation for assessing recreational resource availability across Wayne County. |
| Ilija Jaksic | Conducted exploratory and statistical analysis to evaluate relationships between park availability, household income and physical inactivity, supporting interpretation of the research hypothesis. |
| Rifah Tasniya | Integrated and validated the geographic datasets and developed visualizations and an interactive dashboard to communicate relationships and geographic patterns. |
| Angela Zaitouna | Collected and prepared household income data, establishing the socioeconomic classification necessary to compare recreational availability and health outcomes across income groups. |

Shared responsibilities include research development, discussion, interpretation and presentation.

<a name="repository-structure"></a>

<details>
<summary><strong>Repository Structure</strong></summary>

| File or directory | Description |
| --- | --- |
| `index.html` | Interactive research dashboard |
| `static.html` | Self-contained static research presentation |
| `data/raw/` | Original research datasets |
| `data/cleaned/` | Prepared research datasets |
| `data/integrated/` | Integrated census tract dataset |
| `data/geographic/` | Geographic boundary archives |
| `notebooks/` | Data preparation, integration, statistical analysis and visualization |
| `visualizations/static/` | Static charts and geographic figures |
| `visualizations/interactive/` | Interactive charts and geographic explorer |
| `scripts/` | Visualization generation and regression figure synchronization |
| `assets/` | Website branding assets |
| `requirements.txt` | Python dependencies and recorded versions |
| `.nojekyll` | Static GitHub Pages configuration |
| `.gitignore` | Excludes local caches, environments and obsolete backups from Git |

</details>

<a name="reproducing-the-analysis"></a>

<details>
<summary><strong>Reproducing the Analysis</strong></summary>

The repository includes original inputs, prepared datasets,
the integrated dataset, analytical notebooks and visualization outputs.

### Environment and Dependencies

The analysis was re-executed locally using Python 3.13.5.

Install the documented dependencies from the repository root:

    python3 -m pip install -r requirements.txt

Select an available Python kernel in Jupyter.

### Execution Order

1. Run `notebooks/Wayne_County_Income_Analysis.ipynb`.
2. Run `notebooks/Physical_Activity_CDC_PLACES.ipynb`.
3. Use the supplied prepared park inventory at `data/cleaned/wayne_county_parks_final.csv`.
4. Run `notebooks/Data_Integration.ipynb`.
5. Run `notebooks/Wayne_County_Parks_Inactivity_Analysis.ipynb`.
6. Run `notebooks/Data_Visualization.ipynb`.
7. Regenerate regression figures from the repository root:

       python3 scripts/build_regression_figures.py

The statistical and visualization notebooks can also use the
existing integrated dataset without repeating data preparation.

### Notebook Compatibility

Notebook paths resolve relative to the repository root.
The supplied CDC and ACS filenames are supported directly.
Google Colab-specific income download functionality is optional.
Geographic boundaries are loaded from the supplied local archives.

### Validation and Re-execution

| Validation | Result |
| --- | --- |
| Original data and geographic file integrity | All 10 files preserved byte-for-byte |
| Household income notebook | Successfully re-executed |
| Regenerated income dataset | Matches supplied cleaned dataset |
| Physical inactivity notebook | Successfully re-executed |
| Regenerated physical inactivity dataset | Matches supplied cleaned dataset |
| Data integration notebook | Successfully re-executed |
| Regenerated integrated dataset | Matches supplied integrated dataset |
| Statistical analysis notebook | Successfully re-executed |
| Data visualization notebook | Successfully re-executed |
| Regression figure generation | Successfully re-executed |
| Local dashboard file references | Validated |
| Static presentation images | All 10 match repository images byte-for-byte |

Execution tests were performed in isolated temporary copies
using the existing local Python environment, preserving the
original datasets and presentation files.

### Reproducibility Limitations

The original and prepared park inventories are included, but
the original park-cleaning code is not available. Reproduction
therefore begins with the supplied prepared park inventory.

Successful execution does not establish identical outputs
across all operating systems or dependency versions.
A fresh-environment installation has not been independently tested.

The regression figure builder uses estimates from the statistical
analysis and synchronizes figures and hover coordinates.
Changes to the statistical models require updating those estimates.

### Interactive and Static Presentations

Open `index.html` to view the interactive research dashboard.
Some interactive charts and maps require internet access
for external JavaScript libraries.

For offline viewing, open `static.html` in a web browser.
Presentation images and styles are embedded; no Python
installation or additional files are required.

The final presentation layout is maintained separately from
the analytical notebooks. Regenerating analytical outputs
does not automatically rebuild every embedded presentation asset.

</details>

<a name="technologies"></a>

<details>
<summary><strong>Technologies</strong></summary>

| Category | Technologies |
| --- | --- |
| Programming and Data Analysis | Python · Pandas · NumPy · SciPy |
| Geospatial Analysis | GeoPandas · Shapely |
| Data Visualization | Matplotlib · Plotly · Folium |
| Development & Collaboration | Google Colab · Jupyter · VS Code · Git · GitHub · AI-Augmented Coding |
| Web Technologies | HTML · CSS · JavaScript |

</details>

<a name="data-sources-and-references"></a>

<details>
<summary><strong>Data Sources and References</strong></summary>

- [SEMCOG — ParkFinder](https://maps.semcog.org/parkfinder/) — Park and recreational facility inventory (2023).
- [U.S. Census Bureau — ACS B19013](https://data.census.gov/table/ACSDT5Y2024.B19013?g=050XX00US26163%241400000) — Median household income, Wayne County census tracts (2020–2024 five-year estimates).
- [CDC PLACES — Census Tract Data](https://data.cdc.gov/500-Cities-Places/PLACES-Local-Data-for-Better-Health-Census-Tract-D/cwsq-ngmh/data_preview) — Adult physical inactivity, 2025 release (2023 estimates).
- [U.S. Census Bureau — Michigan census tracts](https://www2.census.gov/geo/tiger/TIGER2024/TRACT/tl_2024_26_tract.zip) — 2024 TIGER/Line Shapefiles.
- [U.S. Census Bureau — Michigan county subdivisions](https://www2.census.gov/geo/tiger/TIGER2024/COUSUB/tl_2024_26_cousub.zip) — 2024 TIGER/Line Shapefiles.
- [U.S. Census Bureau — U.S. county boundaries](https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_county_500k.zip) — 2024 Cartographic Boundary Files (1:500,000).

</details>


---

<p align="center"><sub>Academic group research project · Wayne State University · DSA 6000</sub></p>
