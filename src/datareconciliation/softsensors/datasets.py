"""Classical open benchmarks of soft-sensor research.

The data are not redistributed with the package: they are downloaded on first
use from public copies and cached (in ``$DATARECONCILIATION_DATA`` or
``~/.cache/datareconciliation``). Every loaded array is checked against a
recorded digest of its values (rounded to eight decimals), which does not
depend on the white space or line endings of a particular copy; a mismatch
raises an error naming the cached file to delete.

* :func:`load_debutanizer` -- debutanizer column of an ERG refinery in
  Syracuse, Italy: seven online variables and the butane (C4) content of the
  bottom product, 2394 samples (Fortuna, Graziani, Rizzo and Xibilia, *Soft
  Sensors for Monitoring and Control of Industrial Processes*, Springer 2007).
* :func:`load_sru` -- sulphur recovery unit of the same refinery: five online
  flows and the H2S and SO2 concentrations of the tail gas, 10080 samples
  (same source).
* :func:`load_tep` -- Tennessee Eastman process (Downs and Vogel, 1993) as
  simulated by Braatz and co-workers (Chiang, Russell and Braatz, *Fault
  Detection and Diagnosis in Industrial Systems*, Springer 2001): 52 variables,
  normal operation and 21 faults.

All values of the refinery data sets are normalised to [0, 1] by their
providers, so the numbers in examples are in normalised units.
"""
from __future__ import annotations

import hashlib
import os
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

__all__ = ["data_home", "load_debutanizer", "load_sru", "load_tep", "TEP_VARIABLES", "TEP_FAULTS"]

_RAW = "https://raw.githubusercontent.com"
_SOURCES = {
    "debutanizer_data.txt": {
        "urls": [f"{_RAW}/ML-PSE/Machine_Learning_for_PSE/master/Chapter_ANN/debutanizer_data.txt",
                 f"{_RAW}/aysunrhn/Adaptive-Soft-Sensor-Design/master/Code/debutanizer_data.txt"],
        "sha256": None,  # the public copies differ in white space only: the array digest is checked
    },
    "SRU_data.txt": {
        "urls": [f"{_RAW}/JustusvLiebig/Soft_Sensor_Experiments/master/SIAE/SRU_data.txt"],
        "sha256": "d657801bb68385af7d032111dd0b674fcb267195d7d1157ddde422ea73a562aa",
    },
}
_TEP = f"{_RAW}/camaramm/tennessee-eastman-profBraatz/master"

# SHA-256 (first 16 hex digits) of np.round(array, 8) as float64 bytes, per data set
_ARRAY_DIGEST = {
    "debutanizer": "186eb4e9b1e022e8",
    "sru": "c9ff390707c69d4f",
    "d00.dat": "90f5cf718cd5c9cc",
    "d00_te.dat": "cf39667c1233d9c9",
    "d01.dat": "89123c2f533d9767",
    "d01_te.dat": "c858ee6c67d95883",
    "d02.dat": "78e3e3285d7653f0",
    "d02_te.dat": "4a29127300e4e0b6",
    "d03.dat": "8acd64c20fac3103",
    "d03_te.dat": "b79307f720e78b1b",
    "d04.dat": "748429e64a4dbdc6",
    "d04_te.dat": "0e47377a6222eaf6",
    "d05.dat": "251431508811f85e",
    "d05_te.dat": "09d7ae488ac67b4a",
    "d06.dat": "907ece45d63ccd33",
    "d06_te.dat": "ed7fa9f949ac60f3",
    "d07.dat": "689911b7b6b0bb85",
    "d07_te.dat": "fcdd23337dd3cb85",
    "d08.dat": "4e8245de3c934418",
    "d08_te.dat": "1380012088dea50f",
    "d09.dat": "bec267b1dd735839",
    "d09_te.dat": "577f07f22984561f",
    "d10.dat": "68a054118097883b",
    "d10_te.dat": "a01f5d8ae0e06fff",
    "d11.dat": "5efe8782e750a6db",
    "d11_te.dat": "541cad21f2702d93",
    "d12.dat": "b3b4e2e8ac079390",
    "d12_te.dat": "1327031b952c1be1",
    "d13.dat": "d7dd6f5046872409",
    "d13_te.dat": "5a901da5668db5e4",
    "d14.dat": "36812232097d4e27",
    "d14_te.dat": "ab17d08bb7d2cb7f",
    "d15.dat": "fbe6a1cc23239c24",
    "d15_te.dat": "12c0a79fc79d0338",
    "d16.dat": "17040a16ccccd38c",
    "d16_te.dat": "38a2d27a1a74741e",
    "d17.dat": "5dbc21ea825707c2",
    "d17_te.dat": "3453f1877f139967",
    "d18.dat": "464982497dcf394b",
    "d18_te.dat": "e332117488d27344",
    "d19.dat": "e03b09608fe6604c",
    "d19_te.dat": "e09de3d56fbc16ad",
    "d20.dat": "12edb20b1949e265",
    "d20_te.dat": "35b66e32ca580422",
    "d21.dat": "f91e86ede6767b79",
    "d21_te.dat": "e1fd725a5f283d61",
}

TEP_VARIABLES = (
    [f"XMEAS({i})" for i in range(1, 42)] + [f"XMV({i})" for i in range(1, 12)]
)
TEP_FAULTS = {
    0: "normal operation",
    1: "A/C feed ratio, B composition constant (step)",
    2: "B composition, A/C ratio constant (step)",
    3: "D feed temperature (step)",
    4: "reactor cooling water inlet temperature (step)",
    5: "condenser cooling water inlet temperature (step)",
    6: "A feed loss (step)",
    7: "C header pressure loss (step)",
    8: "A, B, C feed composition (random variation)",
    9: "D feed temperature (random variation)",
    10: "C feed temperature (random variation)",
    11: "reactor cooling water inlet temperature (random variation)",
    12: "condenser cooling water inlet temperature (random variation)",
    13: "reaction kinetics (slow drift)",
    14: "reactor cooling water valve (sticking)",
    15: "condenser cooling water valve (sticking)",
    16: "unknown", 17: "unknown", 18: "unknown", 19: "unknown", 20: "unknown",
    21: "valve for stream 4 fixed at steady-state position",
}


def data_home() -> Path:
    """Folder of the cached data sets."""
    p = Path(os.environ.get("DATARECONCILIATION_DATA", Path.home() / ".cache" / "datareconciliation"))
    p.mkdir(parents=True, exist_ok=True)
    return p


def _fetch(name: str, urls: list[str], sha256: str | None = None) -> Path:
    path = data_home() / name
    if path.exists():
        return path
    errors = []
    for url in urls:
        try:
            with urllib.request.urlopen(url, timeout=60) as r:  # noqa: S310 (fixed https sources)
                data = r.read()
        except OSError as e:
            errors.append(f"{url}: {e}")
            continue
        if sha256 and hashlib.sha256(data).hexdigest() != sha256:
            errors.append(f"{url}: checksum mismatch")
            continue
        tmp = path.with_suffix(".part")
        tmp.write_bytes(data)
        tmp.replace(path)
        return path
    raise OSError(f"could not download {name}; place the file in {data_home()} by hand.\n" + "\n".join(errors))


def _check_digest(a: np.ndarray, key: str, path: Path) -> np.ndarray:
    d = hashlib.sha256(np.ascontiguousarray(np.round(np.asarray(a, float), 8)).tobytes()).hexdigest()[:16]
    if key in _ARRAY_DIGEST and d != _ARRAY_DIGEST[key]:
        raise OSError(f"{path.name}: the values differ from the reference copy (digest {d}, expected "
                      f"{_ARRAY_DIGEST[key]}); delete {path} and load again")
    return a


def _numeric_rows(path: Path) -> np.ndarray:
    rows = []
    for line in path.read_text().splitlines():
        parts = line.split()
        try:
            rows.append([float(v) for v in parts])
        except ValueError:
            continue
    width = max(len(r) for r in rows)
    a = np.array([r for r in rows if len(r) == width])
    if np.allclose(a[0], np.arange(1, width + 1)):  # a header row of column numbers
        a = a[1:]
    return a


def load_debutanizer() -> tuple[pd.DataFrame, pd.Series]:
    """Debutanizer column: inputs ``u1`` ... ``u7`` and the C4 content ``y``.

    Inputs (Fortuna et al. 2007): u1 top temperature, u2 top pressure, u3
    reflux flow, u4 flow to the next process, u5 temperature of the sixth tray,
    u6 and u7 bottom temperatures. The target is the butane content of the
    bottom flow, measured by a gas chromatograph on the overhead of the
    deisopentanizer; its providers shifted it by eight samples to compensate
    the analyser delay. Sampling: 15 min (normalised data).
    """
    src = _SOURCES["debutanizer_data.txt"]
    path = _fetch("debutanizer_data.txt", src["urls"], src["sha256"])
    a = _check_digest(_numeric_rows(path), "debutanizer", path)
    t = pd.RangeIndex(len(a), name="sample")
    X = pd.DataFrame(a[:, :7], index=t, columns=[f"u{i}" for i in range(1, 8)])
    return X, pd.Series(a[:, 7], index=t, name="y")


def load_sru() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Sulphur recovery unit: inputs ``u1`` ... ``u5`` and outputs ``H2S``, ``SO2``.

    Inputs (Fortuna et al. 2007): u1 gas flow in the MEA chamber, u2 air flow
    in the MEA chamber, u3 secondary air flow, u4 gas flow in the SWS chamber,
    u5 air flow in the SWS chamber. Outputs: H2S and SO2 concentrations of the
    tail gas. Sampling: 1 min (normalised data).
    """
    src = _SOURCES["SRU_data.txt"]
    path = _fetch("SRU_data.txt", src["urls"], src["sha256"])
    a = _check_digest(_numeric_rows(path), "sru", path)
    t = pd.RangeIndex(len(a), name="sample")
    X = pd.DataFrame(a[:, :5], index=t, columns=[f"u{i}" for i in range(1, 6)])
    return X, pd.DataFrame(a[:, 5:7], index=t, columns=["H2S", "SO2"])


def load_tep(fault: int = 0, part: str = "train") -> pd.DataFrame:
    """Tennessee Eastman data of Braatz et al. for one fault (0 = normal).

    ``part="train"`` gives 480 samples (500 for the normal data); the fault was
    introduced one hour into the simulation and all recorded samples follow it;
    ``part="test"`` gives 960 samples with the fault introduced after sample
    160 (8 h). Sampling: 3 min. Columns: 41 measurements ``XMEAS(i)`` and 11
    manipulated variables ``XMV(i)``.
    """
    if not 0 <= fault <= 21:
        raise ValueError("fault must be between 0 and 21")
    suffix = "_te" if part == "test" else ""
    name = f"d{fault:02d}{suffix}.dat"
    path = _fetch(f"tep_{name}", [f"{_TEP}/{name}"])
    a = np.loadtxt(path)
    if a.shape[0] == 52 and a.shape[1] != 52:  # d00.dat is stored transposed
        a = a.T
    _check_digest(a, name, path)
    df = pd.DataFrame(a, columns=TEP_VARIABLES)
    df.index = pd.RangeIndex(len(df), name="sample")
    df.attrs["fault"] = fault
    df.attrs["description"] = TEP_FAULTS[fault]
    df.attrs["onset"] = 160 if part == "test" and fault else (0 if fault else None)
    return df
