# Loess Plateau Hydrology — GRACE-TWS & Afforestation (2002–2024)

Companion code, processed data, and figures for the first-author manuscript
currently in review at *Earth's Future* (submission **#2026EF008939**), which
asks whether large-scale afforestation under China's **Grain for Green
Program** (GGP, 1999–present) has caused measurable total water storage (TWS)
depletion on the Loess Plateau between **2002 and 2024**, using the GRACE /
GRACE-FO satellite record.

**Study domain:** ~100–112°E, 34–42°N (~640,000 km²), analyzed at 0.5° grid resolution.

## Research questions
- **H1**  Has TWS shown a statistically significant negative trend over 2002–2024
  after controlling for precipitation variability, concentrated where GGP
  enrollment is most intensive?
- **H2**  Is the negative relationship between afforestation and storage change
  amplified in drier grid cells (**AI = PET/P > 1.0**, i.e. water-limited under
  the UNEP/Budyko convention used throughout this work)?

> ⚠️ **Aridity convention.** This project follows the **PET/P** form of the
> aridity index (higher AI = drier), not the FAO P/PET form. The threshold
> `AI > 1` therefore identifies *water-limited* cells. See Section 7b of the
> notebook for the full classification (arid AI > 2, hyper-arid AI > 20).

## Code & authorship
This repository accompanies the manuscript above. Analysis, figures, and
manuscript text are the author's. **Claude Code** (Anthropic) was used as a
pair-programming assistant during code development, figure iteration, and QA,
disclosed here for transparency; all scientific decisions, dataset choices,
and interpretation are the author's responsibility.

## Repository layout
```
loess_plateau_hydrology_D2.ipynb   Main notebook — runs top-to-bottom
scripts/process_mod16a2.py         Helper: MODIS MOD16A2 8-day → monthly aggregation
data/processed/                    Gridded 0.5° monthly inputs + summary CSVs (committed)
data/raw/                          Raw downloads — gitignored, ~4.3 GB (fetch instructions below)
figures/                           Generated figures (primary / sensitivity / supplementary / eda)
requirements.txt                   Python dependencies
LICENSE-CODE                       MIT — covers source code (.py, .ipynb, configs)
LICENSE-DATA                       CC-BY-4.0 — covers data/processed/ and figures/
```

The committed `data/processed/` outputs are sufficient to **re-run the analysis
and reproduce every figure** without re-downloading the raw datasets.

## Reproducing

### 1. Environment
```bash
git clone https://github.com/parkertikson-gif/loess-plateau-hydrology.git
cd loess-plateau-hydrology
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
jupyter lab loess_plateau_hydrology_D2.ipynb
```
With no further setup, every cell will detect the cached files in
`data/processed/` and run end-to-end.

### 2. (Optional) Re-fetch the raw datasets
Only needed if you want to rebuild `data/processed/` from scratch. All datasets
are public; some require a free registration.

| Dataset | Source | Auth | How the notebook fetches it |
|---|---|---|---|
| GRACE / GRACE-FO mascons <!-- TODO: confirm CSR RL06M vs JPL to match manuscript / .bib --> | NASA PO.DAAC | NASA Earthdata login (free) | `earthaccess.search_data(...)` in Section 3 |
| MODIS MOD13C2 NDVI v061 | NASA LP DAAC | NASA Earthdata login | `earthaccess` in Section 6 |
| MODIS MOD16A3GF annual ET v061 | NASA LP DAAC | NASA Earthdata login | `earthaccess` in Section 11 |
| CHIRPS v2.0 monthly precip | UCSB CHC via IRI/LDEO OPeNDAP | none | OPeNDAP stream in Section 4 |
| TerraClimate AET & PET | NW Knowledge Network THREDDS | none | OPeNDAP stream in Sections 5 / 7 |
| ERA5 2 m air temperature | Google ARCO-ERA5 v3 (public GCS) | none | `gcsfs(token='anon')` in Section 13 |
| G-REALM reservoir altimetry (Xiaolangdi) | USDA G-REALM | none | manual CSV download per Section 7c |
| Shanxi coal production | China NBS monthly bulletins | none | committed in `data/processed/shanxi_coal_*.csv` |

**Earthdata credentials.** Create a free account at
<https://urs.earthdata.nasa.gov/users/new>, then put your credentials in a `.env`
file at the repo root (the file is gitignored):
```
EARTHDATA_USERNAME=your_username
EARTHDATA_PASSWORD=your_password
```
The notebook reads these via `python-dotenv`. If absent, raw-download cells
print a warning and fall back to the cached processed files.

## Key uncertainties
- **Sediment mass retention bias** in GRACE (~+0.85 mm/yr) — causes the trend
  to underestimate true depletion.
- **Xiaolangdi reservoir storage** — corrected via G-REALM altimetry where applied.
- **GRACE/GRACE-FO data gap** (June 2017 – May 2018, 11 months) — bridged via
  linear interpolation validated against GLDAS.
- **GRACE footprint (~300 km)** limits sub-regional spatial resolution.

## Citing
If you use this code or the derived data products, please cite the manuscript
(submission #2026EF008939 in review at *Earth's Future*; this citation will be
updated when the DOI is assigned) and the original dataset providers
(NASA PO.DAAC, NASA LP DAAC, UCSB CHC, NW Knowledge Network, ECMWF, USDA
G-REALM, China NBS).

## License
This repository is dual-licensed:

- **Code** (notebook, scripts, configuration): MIT License — see
  [`LICENSE-CODE`](LICENSE-CODE).
- **Derived data products** (`data/processed/`) and **figures** (`figures/`):
  Creative Commons Attribution 4.0 International (CC-BY-4.0) — see
  [`LICENSE-DATA`](LICENSE-DATA).

Raw upstream datasets retain the licenses of their original providers
(linked above).
