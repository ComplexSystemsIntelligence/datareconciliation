"""Running a soft sensor next to the plant's information systems.

The package does not replace a historian, a DCS or an MLOps platform. It gives
the few pieces that connect a validated model to them, in a form that can be
tested offline with recorded data:

* :class:`Historian` -- a minimal, in-memory stand-in for a process historian
  (tags, time stamps, read and write), used to replay recorded data;
* :class:`SoftSensorRuntime` -- polls new samples, calls a
  :class:`~datareconciliation.lifecycle.SoftSensorService`, writes the
  prediction, its interval and its validity flag back as tags;
* :class:`ShadowDeployment` -- runs a challenger model beside the champion on
  the same inputs and compares them when laboratory values arrive;
* :func:`opcua_write` -- writes values to an OPC UA server (needs ``asyncua``).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

__all__ = ["Historian", "SoftSensorRuntime", "ShadowDeployment", "opcua_write"]


class Historian:
    """Time-stamped values of named tags, kept in memory.

    ``read`` returns a wide frame (time x tags) with the values recorded in a
    time window; ``write`` adds values. Recorded data are loaded with
    :meth:`from_frame` and released sample by sample with ``until`` to replay
    them as if they were arriving online.
    """

    def __init__(self):
        self._data: dict[str, pd.Series] = {}
        self.now = None

    @classmethod
    def from_frame(cls, df: pd.DataFrame) -> "Historian":
        h = cls()
        for c in df.columns:
            h._data[c] = df[c].dropna().astype(float)
        return h

    @property
    def tags(self) -> list[str]:
        return list(self._data)

    def write(self, time, values: dict) -> None:
        for tag, v in values.items():
            s = self._data.get(tag, pd.Series(dtype=float))
            s.loc[time] = float(v)
            self._data[tag] = s

    def read(self, tags, start=None, end=None) -> pd.DataFrame:
        end = self.now if end is None else end
        cols = {}
        for t in tags:
            s = self._data.get(t, pd.Series(dtype=float))
            if start is not None:
                s = s[s.index > start]
            if end is not None:
                s = s[s.index <= end]
            cols[t] = s
        return pd.DataFrame(cols)

    def advance(self, time) -> None:
        """Move the replay clock: only values up to ``time`` are visible."""
        self.now = time


@dataclass
class SoftSensorRuntime:
    """Connect a :class:`~datareconciliation.lifecycle.SoftSensorService` to a
    :class:`Historian`.

    Every :meth:`poll` reads the input tags recorded since the last poll,
    passes them to the service (with the laboratory value when one is
    recorded at the same time stamp), and writes ``<name>``,
    ``<name>.lo``, ``<name>.hi`` and ``<name>.valid`` back. Laboratory values
    written later for samples already processed (the usual case: the result
    arrives hours after sampling) are attached to the original prediction with
    :meth:`SoftSensorService.attach_lab`, once. ``validity`` is an
    optional callable returning False for an input outside the applicability
    domain (e.g. ``ApplicabilityDomain.inside``).
    """

    service: Any
    historian: Historian
    input_tags: list
    lab_tag: str | None = None
    name: str = "softsensor"
    validity: Any = None
    last: Any = None
    _labs: set = field(default_factory=set, repr=False)

    def _late_labs(self) -> int:
        if not self.lab_tag or self.last is None:
            return 0
        n = 0
        for t, v in self.historian.read([self.lab_tag], end=self.last)[self.lab_tag].dropna().items():
            if t not in self._labs:
                self._labs.add(t)
                n += bool(self.service.attach_lab(t, v, arrived=self.historian.now))
        return n

    def poll(self) -> pd.DataFrame:
        self._late_labs()
        X = self.historian.read(self.input_tags, start=self.last).dropna()
        lab = (self.historian.read([self.lab_tag], start=self.last)[self.lab_tag]
               if self.lab_tag else pd.Series(dtype=float))
        out = []
        for t, x in X.iterrows():
            lv = lab.get(t, None) if len(lab) else None
            if lv is not None and np.isfinite(lv):
                self._labs.add(t)
            else:
                lv = None
            r = self.service.observe(x, lv)
            valid = bool(self.validity(x.to_numpy()[None, :])[0]) if self.validity else True
            self.historian.write(t, {self.name: r["prediction"], f"{self.name}.lo": r["lower"],
                                     f"{self.name}.hi": r["upper"], f"{self.name}.valid": float(valid)})
            out.append({**r, "valid": valid})
            self.last = t
        return pd.DataFrame(out)


@dataclass
class ShadowDeployment:
    """Champion and challenger on the same inputs; only the champion's
    prediction is used. :meth:`verdict` compares their errors on the samples
    with laboratory values by a paired test on the squared errors (the
    Diebold--Mariano idea without autocorrelation correction; use labelled
    samples that are far enough apart)."""

    champion: Any
    challenger: Any
    records: list = field(default_factory=list)

    def predict(self, X, lab=None) -> np.ndarray:
        X = np.atleast_2d(np.asarray(X, float))
        a = np.ravel(self.champion.predict(X))
        b = np.ravel(self.challenger.predict(X))
        labs = np.full(len(X), np.nan) if lab is None else np.atleast_1d(np.asarray(lab, float))
        for pa, pb, y in zip(a, b, labs):
            self.records.append({"champion": pa, "challenger": pb, "lab": y})
        return a

    def frame(self) -> pd.DataFrame:
        return pd.DataFrame(self.records)

    def verdict(self, alpha: float = 0.05) -> dict:
        df = self.frame()
        if df.empty or "lab" not in df:
            return {"n": 0, "promote": False, "reason": "no laboratory values"}
        df = df.dropna(subset=["lab"])
        ea = (df["champion"] - df["lab"]) ** 2
        eb = (df["challenger"] - df["lab"]) ** 2
        d = (ea - eb).to_numpy()
        n = len(d)
        if n < 3:
            return {"n": n, "promote": False, "reason": "too few laboratory values"}
        t = d.mean() / (d.std(ddof=1) / np.sqrt(n) + 1e-300)
        p = float(1 - stats.t.cdf(t, n - 1))
        return {"n": n, "rmse_champion": float(np.sqrt(ea.mean())), "rmse_challenger": float(np.sqrt(eb.mean())),
                "t": float(t), "p": p, "promote": bool(p < alpha)}


def _variant_type(value):
    """OPC UA built-in type for a Python value: bool -> Boolean, int -> Int64,
    float -> Double; ``(value, "Float")`` names the type explicitly."""
    if isinstance(value, tuple):
        return value[0], value[1]
    if isinstance(value, (bool, np.bool_)):
        return bool(value), "Boolean"
    if isinstance(value, (int, np.integer)):
        return int(value), "Int64"
    return float(value), "Double"


def opcua_write(endpoint: str, values: dict) -> dict:  # pragma: no cover - needs a server
    """Write ``{node_id: value}`` to an OPC UA server and report each write, e.g.
    ``opcua_write("opc.tcp://host:4840", {"ns=2;s=QI101.PV": 0.183, "ns=2;s=QI101.VALID": True})``.

    The OPC UA type follows the Python type (bool -> Boolean, int -> Int64,
    float -> Double) and must match the data type of the node; give
    ``(value, "Float")`` to name another type. Every node is written
    separately, and the result maps node ids to ``"ok"`` or the error message,
    so a partly failed write is visible; nothing is retried. Uses the
    synchronous client of ``asyncua`` (``pip install asyncua``).
    Authentication, certificates and the write permission of the nodes are
    configured on the server; in production they are not optional.
    """
    try:
        from asyncua.sync import Client, ua
    except ImportError as e:
        raise ImportError("opcua_write needs the asyncua package: pip install asyncua") from e
    status = {}
    with Client(endpoint) as client:
        for node_id, value in values.items():
            v, typ = _variant_type(value)
            try:
                client.get_node(node_id).write_value(ua.DataValue(ua.Variant(v, getattr(ua.VariantType, typ))))
                status[node_id] = "ok"
            except Exception as e:  # noqa: BLE001 - report every failure, keep writing the others
                status[node_id] = f"{type(e).__name__}: {e}"
    return status
