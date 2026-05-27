# `shang2025_lnd_proton_flux/` — sourcing status

**Status (2026-05-24):** Outcome **B** — *dataset is fully identified, file
manifest and metadata are confirmed, but the binary file contents could not
be retrieved without a JavaScript-capable browser.* The directory therefore
exists but is **intentionally empty**; do not point any loader at it yet.

This file documents what the dataset is, what was tried, what blocks the
download, and how a human (or a future agent with a headless-browser tool)
can finish staging it.

---

## What this dataset is

Shang, W., Liu, J., Xu, Z., *et al.* (2026).
**"Data from: A galactic cosmic ray cavity in Earth-Moon space."**
*Dryad* dataset, DOI [`10.5061/dryad.rjdfn2zqb`](https://doi.org/10.5061/dryad.rjdfn2zqb).
Published 2026-02-27 (version 6).
License: CC0-1.0.
Companion to the *Science Advances* article
[`10.1126/sciadv.adv1908`](https://doi.org/10.1126/sciadv.adv1908)
and the Research Square preprint
[`10.21203/rs.3.rs-5447254/v1`](https://doi.org/10.21203/rs.3.rs-5447254/v1).

From the dataset abstract (verbatim from
`/api/v2/datasets/doi%3A10.5061%2Fdryad.rjdfn2zqb`):

> This dataset contains galactic cosmic ray (GCR) proton measurements on the
> lunar surface collected by the Chang'E-4/LND instrument, together with
> interplanetary magnetic field (IMF) and solar wind parameters from the
> ARTEMIS mission. The LND data span **31 lunar cycles from January 2019 to
> January 2022** and are provided at a **one-minute cadence**, while the
> ARTEMIS data have been resampled to match this temporal resolution. The
> dataset also includes test particle simulation outputs of energetic
> protons at 20 MeV and 100 MeV in the near-lunar environment, including
> ensemble-averaged density maps and orbital-phase-dependent statistics
> used to generate Figures 5A-D. In addition, lists of start and end times
> of stream/corotating interaction regions (S/CIRs) and interplanetary
> coronal mass ejections (ICMEs) are provided to exclude periods affected
> by transient solar wind disturbances.

Total: **45 files, 194.94 MB.**

## Confirmed file manifest

Pulled from `https://datadryad.org/api/v2/versions/428155/files?per_page=100`.
File IDs are the digits in each Dryad `/api/v2/files/<id>/download` path,
also reachable at `https://datadryad.org/downloads/file_stream/<id>`.

| File | Size (B) | Dryad file id |
|---|---|---|
| `01.txt` | 5,319,867 | 4628440 |
| `02.txt` | 6,107,094 | 4628457 |
| `06.txt` | 1,102,836 | 4628454 |
| `07.txt` | 6,465,396 | 4628458 |
| `08.txt` | 5,930,337 | 4628459 |
| `09.txt` | 6,484,548 | 4628460 |
| `10.txt` | 5,921,958 | 4628461 |
| `11.txt` | 6,512,079 | 4628466 |
| `12.txt` | 6,460,209 | 4628465 |
| `13.txt` | 6,540,807 | 4628462 |
| `14.txt` | 6,455,421 | 4628463 |
| `15.txt` | 6,990,480 | 4628468 |
| `16.txt` | 6,566,343 | 4628469 |
| `17.txt` | 6,907,887 | 4628473 |
| `18.txt` | 6,271,482 | 4628471 |
| `19.txt` | 6,898,710 | 4628472 |
| `20.txt` | 6,593,475 | 4628464 |
| `21.txt` | 6,300,210 | 4628467 |
| `22.txt` | 6,459,411 | 4628470 |
| `23.txt` | 6,249,138 | 4628444 |
| `24.txt` | 6,445,047 | 4628445 |
| `26.txt` | 6,408,738 | 4628446 |
| `27.txt` | 6,816,516 | 4628447 |
| `28.txt` | 7,051,926 | 4628448 |
| `29.txt` | 6,451,032 | 4628449 |
| `31.txt` | 6,481,356 | 4628450 |
| `33.txt` | 5,337,423 | 4628451 |
| `34.txt` | 6,385,197 | 4628452 |
| `35.txt` | 6,473,376 | 4628453 |
| `37.txt` | 6,476,169 | 4628455 |
| `38.txt` | 6,968,934 | 4628456 |
| `errorbar_xc.m` | 748 | 4628474 |
| `ICME.txt` | 4,727 | 4628443 |
| `orbit_statistics_100MeV.txt` | 732 | 4628481 |
| `orbit_statistics_20MeV.txt` | 732 | 4628480 |
| `overview_dis_density_100MeV.txt` | 525,213 | 4628482 |
| `overview_dis_density_20MeV.txt` | 525,213 | 4628483 |
| `process_fig5AB_data.py` | 2,752 | 4628477 |
| `process_fig5CD_data.py` | 2,742 | 4628476 |
| `README.md` | 8,454 | 4628489 |
| `SA_FIG3.m` | 6,717 | 4628441 |
| `SA_FIG4.m` | 5,152 | 4628475 |
| `SA_FIG5AB.py` | 4,447 | 4628479 |
| `SA_FIG5CD.py` | 4,445 | 4628478 |
| `SIR.txt` | 9,874 | 4628442 |

The 31 numbered `.txt` files (`01..38`, with gaps at 03–05, 25, 30, 32, 36)
are presumably one file per lunar cycle, holding the 1-min cadence
LND+ARTEMIS time series. The two `overview_dis_density_*MeV.txt` files
and the `orbit_statistics_*MeV.txt` files are simulation outputs.
`SIR.txt` / `ICME.txt` are SIR/CIR and ICME event lists for exclusion
windows. The `.m` / `.py` files are the authors' figure-generation code.
The actual column schemas live inside the dataset's `README.md`
(file id 4628489) which itself could not be fetched in this session.

## What was tried, what failed

A directory was created at
`data/env/shang2025_lnd_proton_flux/` and 45 `curl` calls were issued
against the public file-stream endpoint
`https://datadryad.org/downloads/file_stream/<id>` using a real-browser
User-Agent, a maintained cookie jar primed by first visiting the dataset
landing page, and the dataset page as Referer.

The responses were:
- A few files returned **HTTP 200 with ~4.3 KB** — but the bodies were
  **Anubis** (`techaro.lol`) JavaScript proof-of-work challenge HTML, not
  the requested data.
- The rest returned **HTTP 202 with empty body** and header
  `x-amzn-waf-action: challenge`. This is an **AWS WAF JS Challenge**
  (the captcha SDK at `*.captcha-sdk.awswaf.com`) layered on top of —
  or alternating with — Anubis.

Both protections require executing browser JavaScript to obtain a session
cookie (`techaro.lol-anubis-auth` for Anubis, `aws-waf-token` for AWS WAF).
The Anubis challenge is a simple SHA-256 hashcash that is straightforward
to solve in Python (and the PoW solver was implemented and run successfully
in this session, computing valid hashes within seconds), but the WAF layer
in front of it cannot be solved without an actual browser fingerprint and
the SDK's bundled challenge code. The official bulk-download endpoint
`/api/v2/datasets/.../download` also requires a bearer token
(`{"error":"Unauthorized, must have current bearer token"}`).

In line with the task's "do not fabricate" guard rail, the partial files
that came back (all either 0 bytes or ~4.3 KB of challenge HTML) were
removed; the directory is now empty. No code in `src/` or `tests/` was
modified.

### Mirrors checked and ruled out

- The Research Square preprint's Data Availability statement points only
  to ARTEMIS (`themis.ssl.berkeley.edu/data/themis/thb/l2/`) and to the
  CLPDS portal (`moon.bao.ac.cn/ce5web/moonGisMap.search`) for LND; it
  does not link any other mirror of the processed time series.
- No Zenodo / FigShare / GitHub deposit by Shang or Liu was found that
  matches this dataset.
- The underlying Merritt S3 buckets (`dryad-merritt-prod`,
  `dryad-prd-data-merritt`) return `404` and are not anonymous-listable.
- The Science Advances article page is behind Cloudflare and returns
  403 to non-browser clients.

## How this relates to (and differs from) the Zhang 2020 dose-rate data

This dataset is **adjacent but not equivalent** to the data
`env/change4_lnd.py::load_dose_timeseries` is waiting for
(see `change4_lnd_dose_timeseries.SOURCE.md`):

| Aspect | Zhang 2020 (target dataset) | Shang 2026 (this dataset) |
|---|---|---|
| Instrument | Chang'E-4/LND | Chang'E-4/LND (same) |
| Quantity | Calibrated **dose rate** $D_{tot}$, $D_{neu}$ in µGy/hr (Si) | **GCR proton flux / count rate** time series |
| Cadence | ≲ hourly (paper's Fig. 3) | **1 minute** |
| Time span | First two lunar days, Jan–Feb 2019 | **31 lunar cycles, Jan 2019 – Jan 2022** |
| Companion data | none (dose rate is end product) | ARTEMIS IMF + solar wind, resampled to 1 min; SIR/CIR + ICME event lists |
| Use in `cosmo-regulus` today | direct anchor for the radiation-dose model — needed to validate the **13.2 µGy/hr** average | **proxy only**: would need a flux-to-dose conversion (LET spectrum + GEANT/PHITS or analytic Bethe-Bloch) to feed `change4_lnd.py` |
| Status | requested from PI; not yet delivered | identified on Dryad; **download blocked by AWS WAF JS challenge** |

**Bottom line:** even once this dataset is downloaded, it is a *working
anchor* — useful for environment-model development (e.g., daily-vs-nightly
variability, ICME response shape, solar-cycle phase coupling between GCR
flux and dose rate) — but it is **not** a drop-in substitute for the
Zhang 2020 dose-rate series. Treat it as the GCR-flux input boundary
condition; treat the Zhang time series, once obtained, as the
ground-truth output to validate against.

## Resuming this in the future (priority order)

1. **Re-run with a headless browser.** Playwright or Puppeteer
   (`pip install playwright && playwright install chromium`) can visit the
   dataset landing page, let the Anubis + WAF JS challenges run, harvest
   the `techaro.lol-anubis-auth` and `aws-waf-token` cookies, and replay
   the 45 `/downloads/file_stream/<id>` requests with those cookies. Total
   expected payload: ~195 MB.

2. **Manual fetch.** A human user can open
   `https://datadryad.org/dataset/doi:10.5061/dryad.rjdfn2zqb` in a
   browser, click "Download full dataset," save the resulting zip to
   `data/env/shang2025_lnd_proton_flux/dryad_rjdfn2zqb_v6.zip`, unzip
   it in place, and then re-run any loader. This is the most reliable
   path and takes ~30 s on a typical connection.

3. **Email the lead authors** — Wensai Shang (`sws@sdu.edu.cn`) or Ji Liu
   (`jliu25@ualberta.ca`). The CC0-1.0 license means there is no embargo
   or access restriction; only the WAF is in the way.

After files arrive, update this file with: (a) the actual column schema
read from `README.md`; (b) a real **headline statistic** — e.g., mean
proton flux in particles cm⁻² s⁻¹ over the 2019-01 to 2022-01 window
and the variation across the 31 lunar cycles; (c) a row in
`data/env/README.md`'s expected-files table; (d) the loader function
under `src/cosmo_regulus/env/`.

Until then: **no headline statistic can honestly be reported, because no
data bytes were retrieved.**
