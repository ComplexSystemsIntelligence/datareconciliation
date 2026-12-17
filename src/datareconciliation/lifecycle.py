"""Soft sensor lifecycle: versioned models, retraining rules, shadow operation.

The module follows the CRISP-ML(Q) view of a machine learning application
(business and data understanding, data preparation, modelling, evaluation,
deployment, monitoring and maintenance) and the edge/cloud soft sensor
framework of Hanzelik, Kummer and Abonyi (2022). It deliberately depends only
on the standard library, NumPy, pandas and joblib; :func:`log_to_mlflow` uses
MLflow when it is installed.

The distinctive element is that *reconciliation statistics* take part in the
maintenance decisions: a rising rate of balance violations means that the
inputs of the soft sensor can no longer be trusted, which is a different
situation (call the instrument technician) from a slowly growing bias between
laboratory and prediction (retrain the model).
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable

import joblib
import numpy as np
import pandas as pd

from .monitor import population_stability_index

__all__ = ["data_fingerprint", "ModelCard", "ModelRegistry", "RetrainPolicy", "Decision",
           "SoftSensorService", "log_to_mlflow", "STAGES"]

STAGES = ("candidate", "shadow", "production", "archived")


def data_fingerprint(df: pd.DataFrame) -> str:
    """Short SHA-256 fingerprint of a data set (values, index and column names)."""
    h = hashlib.sha256()
    h.update(pd.util.hash_pandas_object(df, index=True).values.tobytes())
    h.update("|".join(map(str, df.columns)).encode())
    return h.hexdigest()[:16]


@dataclass
class ModelCard:
    """What anyone needs to know before trusting a soft sensor version."""

    name: str
    version: int
    target: str
    inputs: list[str]
    training_data: str              # fingerprint
    training_period: tuple[str, str]
    metrics: dict
    reconciliation: dict             # constraint set, sigmas, test level
    intended_use: str = ""
    limitations: str = ""
    stage: str = "candidate"
    created: str = field(default_factory=lambda: _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"))
    history: list = field(default_factory=list)


class ModelRegistry:
    """A minimal file-based model registry (one folder per model name)."""

    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def _dir(self, name):
        d = self.root / name
        d.mkdir(exist_ok=True)
        return d

    def versions(self, name: str) -> pd.DataFrame:
        rows = []
        for f in sorted(self._dir(name).glob("v*.json")):
            c = json.loads(f.read_text())
            rows.append({"version": c["version"], "stage": c["stage"], "created": c["created"],
                         **{f"metric_{k}": v for k, v in c["metrics"].items()}})
        return pd.DataFrame(rows)

    def register(self, model, card: ModelCard) -> ModelCard:
        d = self._dir(card.name)
        existing = [int(f.stem[1:]) for f in d.glob("v*.json")]
        card.version = max(existing, default=0) + 1
        joblib.dump(model, d / f"v{card.version}.joblib")
        (d / f"v{card.version}.json").write_text(json.dumps(asdict(card), indent=2, default=str))
        return card

    def card(self, name: str, version: int) -> ModelCard:
        c = json.loads((self._dir(name) / f"v{version}.json").read_text())
        c["training_period"] = tuple(c["training_period"])
        return ModelCard(**c)

    def load(self, name: str, version: int | None = None, stage: str | None = None):
        if version is None:
            v = self.versions(name)
            v = v[v["stage"] == (stage or "production")]
            if v.empty:
                raise LookupError(f"no {stage or 'production'} version of {name}")
            version = int(v["version"].max())
        return joblib.load(self._dir(name) / f"v{version}.joblib"), self.card(name, version)

    def promote(self, name: str, version: int, stage: str, reason: str = "") -> None:
        """Move a version to a stage; promoting to production archives the previous one."""
        if stage not in STAGES:
            raise ValueError(stage)
        d = self._dir(name)
        if stage == "production":
            for f in d.glob("v*.json"):
                c = json.loads(f.read_text())
                if c["stage"] == "production" and c["version"] != version:
                    c["stage"] = "archived"
                    c["history"].append({"to": "archived", "reason": f"replaced by v{version}"})
                    f.write_text(json.dumps(c, indent=2))
        f = d / f"v{version}.json"
        c = json.loads(f.read_text())
        c["history"].append({"from": c["stage"], "to": stage, "reason": reason,
                             "at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")})
        c["stage"] = stage
        f.write_text(json.dumps(c, indent=2))


@dataclass
class Decision:
    """Outcome of a review. ``codes`` are stable identifiers of the reasons
    (``BALANCE_VIOLATIONS``, ``LAB_BIAS``, ``INPUT_DRIFT``, ``OUT_OF_RANGE``,
    ``LOW_COVERAGE``, ``RETRAIN_POSTPONED``) for programs; ``reasons`` are the
    same in words for people."""

    action: str            # "none", "check_instruments" or "retrain"
    reasons: list[str]
    indicators: dict
    codes: list[str] = field(default_factory=list)


@dataclass
class RetrainPolicy:
    """Rules that turn monitoring indicators into maintenance actions.

    Parameters (defaults are starting points, to be tuned per application)
    ----------
    max_violation_rate : share of samples failing the global balance test in
        the recent window above which the inputs are not trusted.
    max_lab_bias : allowed |mean(lab - prediction)| in units of the validation RMSE.
    max_psi : population stability index of any input above which the inputs
        have drifted out of the training distribution.
    min_coverage : empirical coverage of the prediction intervals below which
        the model is considered miscalibrated.
    max_out_of_range : share of recent samples with at least one input outside
        the range seen in training (with a 5 % margin).
    max_psi : optional limit of the population stability index of the inputs.
        Off by default: with grade changes the input distribution shifts by
        design, so the PSI is informative only for continuous processes.
    """

    max_violation_rate: float = 0.2
    max_lab_bias: float = 1.0
    max_psi: float | None = None
    max_out_of_range: float = 0.2
    min_coverage: float = 0.8
    min_lab_samples: int = 8

    def evaluate(self, violation_rate: float, lab_error: np.ndarray, rmse_validation: float,
                 psi: dict | None = None, coverage: float | None = None,
                 out_of_range: float | None = None) -> Decision:
        reasons, codes, ind = [], [], {"violation_rate": violation_rate}
        instruments = retrain = False
        if violation_rate > self.max_violation_rate:
            instruments = True
            reasons.append(f"balance violations in {violation_rate:.0%} of recent samples")
            codes.append("BALANCE_VIOLATIONS")
        lab_error = np.asarray(lab_error, float)
        lab_error = lab_error[np.isfinite(lab_error)]
        if len(lab_error) >= self.min_lab_samples:
            bias = float(np.mean(lab_error)) / rmse_validation
            ind["lab_bias_rmse"] = bias
            if abs(bias) > self.max_lab_bias:
                retrain = True
                reasons.append(f"laboratory bias of {bias:+.2f} validation RMSE")
                codes.append("LAB_BIAS")
        if psi:
            worst = max(psi, key=psi.get)
            ind["max_psi"] = (worst, psi[worst])
            if self.max_psi is not None and psi[worst] > self.max_psi:
                retrain = True
                reasons.append(f"input drift in {worst} (PSI {psi[worst]:.2f})")
                codes.append("INPUT_DRIFT")
        if out_of_range is not None:
            ind["out_of_range"] = out_of_range
            if out_of_range > self.max_out_of_range:
                retrain = True
                reasons.append(f"{out_of_range:.0%} of recent inputs outside the training range")
                codes.append("OUT_OF_RANGE")
        if coverage is not None:
            ind["coverage"] = coverage
            if coverage < self.min_coverage:
                retrain = True
                reasons.append(f"interval coverage fell to {coverage:.0%}")
                codes.append("LOW_COVERAGE")
        if instruments and retrain:
            # inputs that violate the balances cannot be trusted as training data:
            # the instruments come first, retraining is postponed
            reasons.append("retraining postponed until the instruments are checked")
            codes.append("RETRAIN_POSTPONED")
            retrain = False
        action = {(False, False): "none", (True, False): "check_instruments",
                  (False, True): "retrain"}[(instruments, retrain)]
        return Decision(action, reasons, ind, codes)


@dataclass
class SoftSensorService:
    """Online operation of a soft sensor: reconcile, predict, monitor, decide.

    ``model`` must implement ``predict``; if it also has ``predict_interval``
    (see :class:`~datareconciliation.learning.ConformalRegressor`) the
    intervals are recorded. ``reconciler`` is any object with a
    ``transform(X)`` method (e.g. a fitted
    :class:`~datareconciliation.learning.ReconcilingTransformer`) and
    ``balance_check(x) -> bool`` reports a balance violation for a raw sample.
    """

    model: Any
    reference_inputs: pd.DataFrame
    rmse_validation: float
    policy: RetrainPolicy = field(default_factory=RetrainPolicy)
    reconciler: Any = None
    balance_check: Callable | None = None
    model_version: str | None = None
    log: list = field(default_factory=list, repr=False)

    def step(self, x: pd.Series, lab: float | None = None) -> dict:
        """Predict for one sample; ``lab`` is the laboratory value of this
        sample in the units of the model target, when it is available."""
        X = x.to_frame().T
        violation = bool(self.balance_check(x.to_numpy())) if self.balance_check else False
        Xr = self.reconciler.transform(X) if self.reconciler is not None else X
        if hasattr(self.model, "predict_interval"):
            p, lo, hi = (float(v[0]) for v in self.model.predict_interval(Xr))
        else:
            p = float(np.ravel(self.model.predict(Xr))[0])
            lo = hi = np.nan
        rec = {"time": x.name, "prediction": p, "lower": lo, "upper": hi, "violation": violation,
               "lab": np.nan if lab is None else float(lab), "lab_arrived": x.name if lab is not None else None,
               "model_version": self.model_version}
        self.log.append(rec)
        return rec

    def attach_lab(self, time, value: float, arrived=None) -> bool:
        """Attach a laboratory value that arrives after its sample was predicted.

        The value is matched to the prediction made for the sampling ``time``;
        the original prediction and model version are kept, and ``arrived``
        (the time the result became available) is recorded. Returns ``False``
        if no prediction exists for that time or a value is already attached,
        so a repeated event is not counted twice.
        """
        for rec in reversed(self.log):
            if rec["time"] == time:
                if np.isfinite(rec["lab"]):
                    return False
                rec["lab"] = float(value)
                rec["lab_arrived"] = arrived
                return True
        return False

    def frame(self) -> pd.DataFrame:
        return pd.DataFrame(self.log).set_index("time")

    def review(self, window: int = 200) -> Decision:
        df = self.frame().iloc[-window:]
        lab = df["lab"] - df["prediction"]
        cov = None
        has = df["lab"].notna() & df["lower"].notna()
        if has.sum() >= self.policy.min_lab_samples:
            cov = float(((df.loc[has, "lab"] >= df.loc[has, "lower"]) &
                         (df.loc[has, "lab"] <= df.loc[has, "upper"])).mean())
        psi = oor = None
        if len(self._inputs):
            cur = pd.DataFrame(self._inputs[-window:])
            common = [c for c in self.reference_inputs.columns if c in cur]
            psi = {c: population_stability_index(self.reference_inputs[c], cur[c]) for c in common}
            lo, hi = self.reference_inputs[common].min(), self.reference_inputs[common].max()
            span = (hi - lo).abs()
            outside = (cur[common] < lo - 0.05 * span) | (cur[common] > hi + 0.05 * span)
            oor = float(outside.any(axis=1).mean())
        return self.policy.evaluate(float(df["violation"].mean()), lab.to_numpy(), self.rmse_validation,
                                    psi, cov, oor)

    # raw inputs are kept for the drift indicators
    @property
    def _inputs(self):
        if not hasattr(self, "_buf"):
            self._buf = []
        return self._buf

    def observe(self, x: pd.Series, lab: float | None = None) -> dict:
        """:meth:`step` and keep the raw input for drift statistics."""
        self._inputs.append(x.to_dict())
        return self.step(x, lab)


def log_to_mlflow(model, card: ModelCard, artifacts: dict | None = None) -> str | None:  # pragma: no cover
    """Log a model version to MLflow if MLflow is installed; returns the run id."""
    try:
        import mlflow
    except ImportError:
        return None
    with mlflow.start_run(run_name=f"{card.name}-v{card.version}") as run:
        mlflow.log_params({"target": card.target, "n_inputs": len(card.inputs),
                           "training_data": card.training_data})
        mlflow.log_metrics({k: float(v) for k, v in card.metrics.items()})
        mlflow.log_dict(asdict(card), "model_card.json")
        mlflow.log_dict(card.reconciliation, "reconciliation.json")
        mlflow.sklearn.log_model(model, "model")
        for name, path in (artifacts or {}).items():
            mlflow.log_artifact(path, name)
        return run.info.run_id
