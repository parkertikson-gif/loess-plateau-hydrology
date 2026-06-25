# Figure SI — Shanxi Temporal Test (v3): Source Documentation

**File**: `figures/primary/fig_si_shanxi_temporal_v3.{png,pdf}`
**Generated**: 2026-05-02
**Generator**: notebook Section 29 (`section29-code-fig-shanxi-v3`)
**Replaces**: interpolated coal-production overlay in
`figures/sensitivity/fig_29_shanxi_temporal.png` (kept on disk for
provenance).

---

## 1. Primary data source

**Coal production**:

> National Bureau of Statistics of China (NBS).
> *Monthly statistics by province — Shanxi province raw coal output*.
> Database: "Monthly By Province"; indicator:
> "Output of Coal, Current Period (10000 tons)" and
> "Output of Coal, Accumulated (10000 tons)".
> Time coverage: January 2000 – December 2025.
> Accessed 2026-05-02.
> Local cache: `data/raw/coal/Shanxi_Output_Coal.csv` (10,890 bytes).

**TWS, NDVI, AI, ET** (unchanged from v1/v2 of the figure): GRACE/GRACE-FO
CSR RL06M mascons, MODIS MOD13C2, TerraClimate PET, CHIRPS v2.0, MOD16A3GF.
See top-of-notebook citations.

---

## 2. Annual coal production values used

All values are **raw coal** (原煤), reported by NBS in 10⁴ tons and converted
to Mt by ÷100. Annual sums computed per the methodology in §3 below.

| Year | Annual production (Mt) | Effective months | Complete? | Source / method |
|-----:|-----------------------:|:----------------:|:---------:|:---|
| 2000 | **NaN** | 10 | False | NBS Current Period sum |
| 2001 | 217.49 | 12 | True | NBS Current Period sum |
| 2002 | 242.90 | 12 | True | NBS Current Period sum |
| 2003 | 291.96 | 12 | True | NBS Current Period sum |
| 2004 | 372.02 | 12 | True | NBS Current Period sum |
| 2005 | 437.45 | 12 | True | NBS Current Period sum |
| 2006 | 495.80 | 12 | True | NBS Current Period sum |
| 2007 | 566.47 | 12 | True | NBS Current Period sum |
| 2008 | 595.88 | 12 | True | NBS Current Period sum |
| 2009 | 588.15 | 12 | True | NBS Current Period sum |
| 2010 | **NaN** | 5 | False | NBS Current Period sum |
| 2011 | **NaN** | 3 | False | NBS Current Period sum |
| 2012 | **NaN** | 0 | False | NBS Current Period sum |
| 2013 | **NaN** | 0 | False | NBS Current Period sum |
| 2014 | **NaN** | 0 | False | NBS Current Period sum |
| 2015 | 934.46 | 12 | True | NBS Accumulated[Feb] + Current Period[Mar..Dec] |
| 2016 | 810.27 | 12 | True | NBS Accumulated[Feb] + Current Period[Mar..Dec] |
| 2017 | 850.57 | 12 | True | NBS Accumulated[Feb] + Current Period[Mar..Dec] |
| 2018 | 875.68 | 12 | True | NBS Accumulated[Feb] + Current Period[Mar..Dec] |
| 2019 | 961.95 | 12 | True | NBS Accumulated[Feb] + Current Period[Mar..Dec] |
| 2020 | 1051.33 | 12 | True | NBS Accumulated[Feb] + Current Period[Mar..Dec] |
| 2021 | 1175.14 | 12 | True | NBS Accumulated[Feb] + Current Period[Mar..Dec] |
| 2022 | 1298.56 | 12 | True | NBS Accumulated[Feb] + Current Period[Mar..Dec] |
| 2023 | 1372.28 | 12 | True | NBS Accumulated[Feb] + Current Period[Mar..Dec] |
| 2024 | 1272.72 | 12 | True | NBS Accumulated[Feb] + Current Period[Mar..Dec] |
| 2025 | 1327.55 | 12 | True | NBS Accumulated[Feb] + Current Period[Mar..Dec] |

**Coverage**: 21 of 26 years complete. **Gap**: 2010–2014 (5 years), per §3.

---

## 3. Methodology and assumptions

**Unit conversion**: NBS reports values in 万吨 (10⁴ tons). Conversion to
Mt: ÷100. (Sanity check: 100 × 10,000 t = 1 Mt = 10⁶ t.)

**Annual aggregation** depends on the reporting convention NBS uses, which
**changed in 2015**:

- **Pre-2015 years (2001–2009)**: NBS reports individual monthly values for
  every month including January and February. Annual = sum of 12 monthly
  values from the "Current Period (10000 tons)" row.

- **2015 onward (2015–2025)**: NBS bundles January and February to mitigate
  Chinese New Year reporting effects: individual Jan and Feb values are
  blank in "Current Period", but the combined Jan+Feb total is captured by
  the February value of the "Accumulated (10000 tons)" row.
  Annual = Accumulated[Feb] + sum(Current Period[Mar..Dec]).

**Gap years (2010–2014)**: NBS monthly series is incomplete or missing:

- 2010: months 1–5 reported (Jan–May), months 6–12 missing
- 2011: months 1–3 reported (Jan–Mar), months 4–12 missing
- 2012, 2013, 2014: no monthly data at all (neither Current Period nor
  Accumulated)

Per project specification (`Steps 1-3 instruction`), partial years are
**not** summed and **not** interpolated; they are reported as **NaN** and
rendered as a visible gap on the figure.

**Other gaps**:

- 2000-01 and 2000-09 are individually missing (within an otherwise-reported
  year). 2000 is also reported as NaN. The figure starts at 2001.
- 2025 is included (full coverage Jan-Dec 2025) for completeness; values
  may be subject to NBS revision in 2026.

**Fit method**: PCHIP (Piecewise Cubic Hermite Interpolating Polynomial,
`scipy.interpolate.PchipInterpolator`) fitted separately on each side of
the 2010–2014 gap:

- Segment 1: 2001–2009 (n = 9 annual knots)
- Segment 2: 2015–2025 (n = 11 annual knots)

PCHIP was chosen over `scipy.interpolate.CubicSpline` because it is
monotonicity-preserving and does not exhibit endpoint overshoot artefacts
that classical natural-cubic splines can produce on small samples. The fit
exactly reproduces every annual knot to within < 0.01 Mt (verified at
build time).

The two spline segments are rendered as separate curves with **no
connecting line** through the gap.

---

## 4. Verification against existing fig_29 anchor years

The existing fig_29 used five "confirmed" anchor years compiled from
secondary aggregators (GEM Wiki, Xinhua, gov.cn). Comparison with the
present NBS extraction:

| Year | Existing fig_29 (Mt) | NBS-derived (Mt) | Δ (%) | Match? |
|-----:|---------------------:|-----------------:|------:|:------:|
| 2008 | 660 | 595.88 | −9.7% | ✗ |
| 2009 | 635 | 588.15 | −7.4% | ✗ |
| 2016 | 832 | 810.27 | −2.6% | ✓ |
| 2023 | 1378 | 1372.28 | −0.4% | ✓ |
| 2024 | 1270 | 1272.72 | +0.2% | ✓ |

The 2008 and 2009 discrepancies (>5%) were reviewed and explained as
**NBS retrospective revisions of preliminary figures**: GEM Wiki cites a
2009 official statement of "the previous year's 660 million tonnes",
which was a then-current preliminary figure. NBS subsequently revised
the historical series; the 595.88 Mt and 588.15 Mt values reflect the
revised series as of 2026-05-02.

Decision (per project lead, May 2026): **trust NBS as the authoritative
primary source**; the 7–10% discrepancy with secondary aggregators does
not change the qualitative argument that TWS decline proceeds smoothly
through coal-production milestones.

---

## 5. Reviewer-facing caveats

- The 2010–2014 gap in the NBS database is not a methodological choice;
  it reflects what is publicly available. The qualitative argument that
  TWS decline does not respond to coal-production milestones does not
  depend on these years (the TWS time series is continuous, and the
  Theil-Sen trend is fitted on the full 2002–2024 record regardless of
  whether coal data is present in any given year).
- Pre-2015 NBS monthly publication included individual Jan and Feb
  values; from 2015 onward, the NBS combines Jan + Feb cumulative data
  to mitigate Chinese New Year reporting effects. The annual aggregation
  scheme handles this transition explicitly (see §3); resulting
  values are directly comparable across the methodological boundary.
- Coal type is **raw coal** (原煤), i.e., extracted-tonnage. The
  saleable-coal series is a different indicator and is not used here.

---

## 6. Reproducibility

To regenerate the figure from scratch:

1. Re-export the NBS Shanxi monthly coal series (via a Chinese-statistics
   subscription database; CEIC and the CSV provided here both source it
   directly from NBS). Save to `data/raw/coal/Shanxi_Output_Coal.csv`.
2. Run the notebook end-to-end (Section 29 produces both PNG and PDF).
   Annual values are saved to `data/processed/shanxi_coal_annual.csv` and
   monthly values to `data/processed/shanxi_coal_monthly.csv`.

---

## 7. Recommended manuscript attribution

```
Coal production data: National Bureau of Statistics of China, Shanxi
province monthly raw coal output series (database: "Monthly By Province",
indicator: "Output of Coal, Current Period (10000 tons)"), accessed
2026-05-02. The 2010–2014 monthly series is unavailable in the
NBS database and is shown as a gap; the qualitative argument that TWS
decline proceeds smoothly through coal production fluctuations does not
depend on values during this period.
```
