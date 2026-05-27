# `change4_lnd_dose_timeseries.csv` — sourcing status

**Status (2026-05-23):** Outcome **C** — *no machine-readable Chang'E-4 LND
dose-rate time-series is currently downloadable without authentication or
direct contact with the LND team.* The CSV is therefore **intentionally absent**
from this directory so that `env/change4_lnd.py::load_dose_timeseries` will fail
loudly rather than silently consume a fabricated file.

The exact data the project needs — a time-stamped record of
$D_{tot}$, $D_{neu}$ (and ideally penetrating-particle flux) at the cadence
plotted in Fig. 3 of Zhang et al. (2020) — exists, but every public path to
it is currently broken or behind a registered-user portal. Details and next
steps below.

---

## What the paper itself says

Zhang, S., R. F. Wimmer-Schweingruber, J. Yu, *et al.*
"First measurements of the radiation dose on the lunar surface."
*Science Advances* **6**, eaaz1334 (25 Sept 2020).
DOI [10.1126/sciadv.aaz1334](https://doi.org/10.1126/sciadv.aaz1334),
PMC mirror [PMC7518862](https://pmc.ncbi.nlm.nih.gov/articles/PMC7518862/),
open-access PDF mirror
[europepmc.org/articles/PMC7518862?pdf=render](https://europepmc.org/articles/PMC7518862?pdf=render).

The paper's full "Data and materials availability" statement (verbatim,
page 5 of the PDF):

> The data used in this report are being made available by the Chinese
> Lunar Exploration Space Engineering Center (LESEC) at their website
> http://moon.bao.ac.cn/index_en.jsp. All data needed to evaluate the
> conclusions in the paper are available at Dryad under doi:
> 10.5061/dryad.7h44j0zs1. Additional data related to this paper may be
> requested from the first author (S.Z.).

The only fully tabulated numbers in the paper itself are in **Table 1**,
which gives two scalar averages (not a time series). For convenience:

| Component | Measured | RTG/RHU background | Final dose rate in Si |
|---|---|---|---|
| Total       | 18.4 ± 0.4 µGy/hr | 5.2 ± 0.6 | **13.2 ± 0.7 µGy/hr** |
| Neutral     | 4.7 ± 0.1  µGy/hr | 1.7 ± 0.5 | **3.1 ± 0.5  µGy/hr** |
| Charged (= total − neutral) | 13.7 ± 0.4 µGy/hr | 3.5 ± 0.8 | **10.2 ± 0.9 µGy/hr** |

Averaging window: lunar daytime, with the intervals **11 Jan 2019 14:41 UT
to 3 Feb 2019 07:53 UT** excluded (rover-piggyback period and TCS-active
period). Reported daily dose equivalent: **1369 µSv/day**, ⟨Q⟩ = 4.3 ± 0.7.

**Per-lunar-day averages are not given in the paper.** The time evolution
is presented only as **Fig. 3**, with four panels (total dose, neutral
dose, charged-particle dose, penetrating flux) spanning 3–12 January and
31 January – 10 February 2019, at roughly hourly resolution. The figure
image is reproduced in PMC at
`https://cdn.ncbi.nlm.nih.gov/pmc/blobs/0b44/7518862/0ca0d2a3a31e/aaz1334-F3.jpg`.

A two-year follow-up by the same instrument team reports an updated average
of **12.66 ± 0.45 µGy/hr** total and **2.67 ± 0.16 µGy/hr** neutral
([Hou et al., *Chinese J. Space Sci.* 41(3), 439, 2021](https://cjss.ac.cn/en/article/doi/10.11728/cjss2021.03.439)),
again as aggregates, not as a downloadable time series.

---

## What was tried (and what failed)

### 1. Dryad — `doi:10.5061/dryad.7h44j0zs1`
The DOI cited in the paper. Currently **unreachable**. Both the public page
and the v2 API confirm the dataset is registered (Dryad id 52273) but not
viewable:

```
$ curl -sL https://datadryad.org/dataset/doi:10.5061/dryad.7h44j0zs1
HTTP/2 404
$ curl -s https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.7h44j0zs1
{"identifier":"doi:10.5061/dryad.7h44j0zs1","id":52273,
 "message":"Identifier cannot be viewed. Either you lack permission to
            view it, or it is missing required elements."}
$ curl -s .../versions  →  count: 0   ← no published versions
```

Most likely explanation: the dataset was submitted but withdrawn or never
published past curation. A related Dryad deposit from the same group,
[`dryad.rjdfn2zqb`](https://datadryad.org/dataset/doi:10.5061/dryad.rjdfn2zqb)
("Data from: A galactic cosmic ray cavity in Earth-Moon space," Shang
*et al.* 2025), *is* live and reachable, but it contains LND **proton-flux**
time series (31 lunar cycles, Jan 2019 – Jan 2022, 1-min cadence) — **not**
dose-rate. It could become a useful cross-check dataset if `cosmo-regulus`
ever adds a flux-vs.-dose conversion path; download flow via the official
v2 API works (file ids 4628440-4628489), once one solves the
Anubis proof-of-work challenge on the file-stream endpoint.

### 2. CLPDS / moon.bao.ac.cn — `doi:10.12350/CLPDS.GRAS.CE4.LND-0A.vA`
The official Chinese mission archive. The DOI resolves to
`https://moon.bao.ac.cn/ce5web/searchOrder_hyperSearchData.search?pid=CE4/LND/level/0A`,
which is an order/download portal in a JS SPA that requires user
registration (Chinese ID / institutional sign-up) before any download
link is exposed. **No anonymous download path was found.**

### 3. Science Advances supplementary materials
Science.org is Cloudflare-fronted and returns 403 to non-browser clients
for both the supplement endpoint
(`/doi/suppl/10.1126/sciadv.aaz1334`) and the supplementary-PDF endpoint
(`/action/downloadSupplement?...aaz1334_sm.pdf`). The supplement is
referenced as `aaz1334_sm.pdf` in the paper but is **not mirrored** on
PMC, EuropePMC, or any open-archive copy found in this search. Reading
the paper text indicates the supplement contains figures and additional
discussion only — no time-series tables.

### 4. University of Kiel / IEAP
The LND PI's group page
([`www.ieap.uni-kiel.de/et/people/wimmer/`](https://www.ieap.uni-kiel.de/et/people/wimmer/))
hosts no LND data directory — only a 2019 LSPC talk PDF.
[`gitlab.physik.uni-kiel.de/groups/LND0/-/shared`](https://gitlab.physik.uni-kiel.de/groups/LND0/-/shared)
exists but requires authentication to enumerate.
[`opendata.uni-kiel.de`](https://opendata.uni-kiel.de/) returns zero hits
for "LND". The DLR Aerospace-Medicine co-author institute likewise hosts
nothing public.

### 5. NASA PDS / NSSDC mirrors
No mirror found. Chang'E payload data is not in PDS3/PDS4. Camera and
LPR data is on `clpds.bao.ac.cn` (same portal as above), again behind
registration.

### 6. arXiv / Zenodo / figshare / GitHub
- No arXiv preprint of the dose paper itself.
- No Zenodo or figshare deposit matching "LND dose" or
  "Chang'E-4 dose-rate."
- `github.com/siyu6974/ChangE_4_data_playground` handles only PCAM/TCAM
  imagery, not LND.

---

## How to actually obtain the data (priority order for a human follow-up)

1. **Email the LND PI**, Prof. Robert F. Wimmer-Schweingruber,
   `wimmer@physik.uni-kiel.de` (corresponding author of the paper).
   Ask specifically for the **per-cadence calibrated dose-rate time series
   shown in Fig. 3** (total dose in detector B, neutral dose in C1)
   for the first two lunar days. Mention you also want any longer
   2019–2024 record they're willing to share for cross-day variability
   modeling. The PI is the documented escalation path
   ("requested from the first author (S.Z.)" / "from the corresponding
   author" in the paper).

2. **Register on `moon.bao.ac.cn`** (CLPDS) and order the Level-2A LND
   product `CE4/LND/level/0A` via the DOI
   [10.12350/CLPDS.GRAS.CE4.LND-0A.vA](https://dx.doi.org/10.12350/CLPDS.GRAS.CE4.LND-0A.vA).
   Registration requires identity verification but is open to non-Chinese
   nationals via the international portal.

3. **Digitize Fig. 3 of the paper.** As a last-resort backup, the figure
   image is freely available
   ([PMC JPEG](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/0b44/7518862/0ca0d2a3a31e/aaz1334-F3.jpg))
   and could be vectorized to recover an approximate hourly-cadence
   series (~200 points per panel) using e.g. `WebPlotDigitizer`. The
   error this introduces is dominated by axis-read uncertainty
   (~0.1–0.2 µGy/hr) and is probably acceptable for a sanity-check
   reproduction of the 13.2 µGy/hr average. **A digitized series should
   be saved with a clear `provenance: "digitized from Fig. 3"` column and
   not be mistaken for primary data.**

Whichever path produces a CSV, it should land here as
`change4_lnd_dose_timeseries.csv` with at minimum these columns:

```
timestamp_utc, dose_rate_total_uGy_per_hr_Si, dose_rate_neutral_uGy_per_hr_Si,
  lunar_day_id, source_flag
```

and the import path in `src/cosmo_regulus/env/change4_lnd.py` should be
updated to assert the average over the unflagged rows reproduces
**13.2 ± 1 µGy/hr** (paper, two lunar days) or **12.66 ± 0.45 µGy/hr**
(two-year follow-up) within tolerance, as a load-time guard against
silent corruption of the file.
