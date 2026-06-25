# Loess Plateau Hydrology – Deliverable 2

## Project Overview
This is a graduate hydrology project analyzing whether large-scale afforestation under China's Grain for Green Program (GGP, 1999–present) has caused measurable total water storage depletion on the Loess Plateau between 2002 and 2024, using the GRACE/GRACE-FO satellite record.

## Research Questions
- H1: Has TWS shown a statistically significant negative trend over 2002–2024 after controlling for precipitation variability, concentrated where GGP enrollment is most intensive?
- H2: Is the negative relationship between afforestation and storage change amplified in drier grid cells (AI > 1.0)?

## Study Domain
Loess Plateau: ~100–112°E, 34–42°N (~640,000 km²), analyzed at 0.5° grid resolution.

## Datasets
1. GRACE/GRACE-FO CSR RL06M mascons – primary outcome (TWS anomaly, cm EWH, ~50km/0.5°, 2002–2024)
2. CHIRPS v2.0 – monthly precipitation (5km, 1981–present)
3. MODIS MOD16A2 – 8-day ET (500m, 2000–present)
4. MODIS MOD13C2 – monthly NDVI (0.05°, 2000–present) [replaces MOD44B per professor feedback]
5. ERA5-Land – PET for aridity index (9km, monthly)
6. G-REALM – reservoir altimetry for GRACE correction

## Analytical Pipeline
1. Download and clip all datasets to Loess Plateau bounding box
2. Aggregate all inputs to 0.5° monthly resolution
3. GRACE gap-bridging (2017–2018, 11 months) via linear interpolation validated against GLDAS
4. Reservoir storage correction (Xiaolangdi Dam, G-REALM)
5. Sediment bias quantification (~0.85 mm/yr positive bias in GRACE trend)
6. Theil-Sen slope + Mann-Kendall significance test at each grid cell
7. NDVI trend analysis (greening signal, same grid)
8. Spatial correlation: TWS trend vs. NDVI trend vs. aridity index

## Deliverable Requirements
- 8–10 page written report
- Fully runnable Python notebook (.ipynb)
- Each code section commented with contributor name (Parker Tikson)
- Notebook runs top-to-bottom without errors
- All figures labeled with units

## Key Uncertainties
- Sediment mass retention bias (~0.85 mm/yr) causes GRACE to underestimate true depletion
- Xiaolangdi reservoir storage corrections must be subtracted from GRACE signal
- GRACE/GRACE-FO 11-month gap (June 2017–May 2018) requires interpolation
- GRACE footprint (~300km) limits ability to resolve sub-regional spatial patterns

## Python Environment
Use: numpy, pandas, xarray, matplotlib, cartopy, scipy, earthaccess, requests, statsmodels
Notebook file: loess_plateau_hydrology_D2.ipynb
