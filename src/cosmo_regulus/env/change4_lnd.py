"""Chang'E-4 Lunar Lander Neutrons and Dosimetry (LND) data.

Primary source:
    Zhang et al., "First measurements of the radiation dose on the lunar surface,"
    Science Advances 6:eaaz1334 (2020).
    https://pmc.ncbi.nlm.nih.gov/articles/PMC7518862/

Headline measurement: 13.2 +/- 1 microGy/hr in Si on the lunar far-side surface,
or ~116 mGy(Si)/yr unshielded. Average quality factor <Q> ~= 4.3.

This is the *primary* environment reference. Every downstream lambda_SEU number
in this project must be traceable back to this measurement.

TODO:
- compute_let_spectrum(): derive LET spectrum from dose + quality factor
  (needs the actual time series; blocked on CSV acquisition)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

# Published headline numbers (Zhang et al. 2020)
LND_SURFACE_DOSE_RATE_uGy_per_hr: float = 13.2  # in silicon, +/- 1
LND_QUALITY_FACTOR: float = 4.3  # dimensionless

# Annual dose at unshielded surface, derived
LND_SURFACE_DOSE_mGy_per_year: float = (
    LND_SURFACE_DOSE_RATE_uGy_per_hr * 24 * 365.25 / 1000.0
)  # ~= 115.7 mGy(Si)/yr

# CSV columns as specified in data/env/change4_lnd_dose_timeseries.SOURCE.md
_CSV_COLUMNS = (
    "timestamp_utc",
    "dose_rate_total_uGy_per_hr_Si",
    "dose_rate_neutral_uGy_per_hr_Si",
    "lunar_day_id",
    "source_flag",
)

# Default path: repo_root/data/env/change4_lnd_dose_timeseries.csv
# This file lives at src/cosmo_regulus/env/change4_lnd.py, so 4 parents = repo root.
_DEFAULT_CSV_PATH: Path = (
    Path(__file__).parent.parent.parent.parent / "data" / "env" / "change4_lnd_dose_timeseries.csv"
)

# source_flag values considered bad/invalid; rows with these values are skipped.
_BAD_FLAGS: frozenset[str] = frozenset({"bad", "invalid", "excluded"})


def load_dose_timeseries(data_path: Path | str | None = None) -> np.ndarray:
    """Load the Chang'E-4 LND dose-rate time series from CSV.

    Parameters
    ----------
    data_path:
        Path to the CSV file. Defaults to
        ``<repo_root>/data/env/change4_lnd_dose_timeseries.csv``.

    Returns
    -------
    np.ndarray
        Numpy structured array with dtype fields:
            - ``timestamp_utc``                  (U32, ISO-8601 string)
            - ``dose_rate_total_uGy_per_hr_Si``  (f8, float64)
            - ``dose_rate_neutral_uGy_per_hr_Si``(f8, float64)
            - ``lunar_day_id``                   (U16, string identifier)
            - ``source_flag``                    (U32, provenance flag)

        Rows where ``source_flag`` is one of {bad, invalid, excluded} are
        dropped before returning.

    Raises
    ------
    FileNotFoundError
        If the CSV file does not exist at the resolved path.
    """
    path = Path(data_path) if data_path is not None else _DEFAULT_CSV_PATH

    if not path.exists():
        raise FileNotFoundError(
            f"Chang'E-4 LND dose-rate time series not found at: {path}\n"
            "See data/env/change4_lnd_dose_timeseries.SOURCE.md for sourcing instructions."
        )

    # Formats pair positionally with _CSV_COLUMNS (single source of truth for names).
    _CSV_FORMATS = ("U32", "f8", "f8", "U16", "U32")
    dtype = np.dtype(list(zip(_CSV_COLUMNS, _CSV_FORMATS)))

    raw = np.genfromtxt(
        path,
        delimiter=",",
        dtype=dtype,
        names=True,
        encoding="utf-8",
        skip_header=0,  # names=True already consumes the header row
        invalid_raise=False,  # skip malformed rows rather than hard-crash
    )

    # Ensure we always work with a 1-D array (genfromtxt returns 0-D for single rows)
    raw = np.atleast_1d(raw)

    # Drop rows with known bad source_flag values. dtype=bool ensures an
    # empty result (header-only CSV) returns an empty array rather than
    # raising IndexError from an inferred-float index array.
    mask = np.array(
        [str(row["source_flag"]).strip().lower() not in _BAD_FLAGS for row in raw],
        dtype=bool,
    )
    return raw[mask]


def reproduce_published_number(ts: np.ndarray | None = None) -> float:
    """Derive annual dose (mGy/yr) from the loaded time series.

    Should reproduce ~116 mGy(Si)/yr (Zhang et al. 2020 Table 1:
    13.2 +/- 1 µGy/hr). A discrepancy > 5% is a signal that either the
    time series data is corrupted or the sourcing procedure deviated from
    the paper's averaging window.

    Parameters
    ----------
    ts:
        Structured array returned by :func:`load_dose_timeseries`. If None,
        ``load_dose_timeseries()`` is called automatically.

    Returns
    -------
    float
        Annual dose in mGy(Si)/yr.
    """
    if ts is None:
        ts = load_dose_timeseries()

    if ts.size == 0:
        raise ValueError(
            "No valid rows in LND time series after source_flag filtering; "
            "cannot reproduce published dose."
        )

    mean_rate_uGy_per_hr: float = float(np.mean(ts["dose_rate_total_uGy_per_hr_Si"]))
    return mean_rate_uGy_per_hr * 24 * 365.25 / 1000.0


def _table1_aggregate_ts() -> np.ndarray:
    """Single-row synthetic array from Table 1 of Zhang et al. 2020.

    Used only for unit tests and as documentation. Not a time series.

    Returns
    -------
    np.ndarray
        Structured array with fields:
            - ``dose_rate_total_uGy_per_hr_Si``   (f8): 13.2 µGy/hr
            - ``dose_rate_neutral_uGy_per_hr_Si`` (f8):  3.1 µGy/hr
    """
    dtype = np.dtype(
        [
            ("dose_rate_total_uGy_per_hr_Si", "f8"),
            ("dose_rate_neutral_uGy_per_hr_Si", "f8"),
        ]
    )
    row = np.array([(13.2, 3.1)], dtype=dtype)
    return row
