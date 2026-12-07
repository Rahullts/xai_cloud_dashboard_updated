# =============================================================
# api.py -- Refactored for Phase 3E & Render Free-Tier Optimization
# Serves the integrated temporal prediction + XAI pipeline with:
#   - Fast zero-sklearn startup loading deterministic Seed-42 weights
#   - Isolated per-tab session state & locks (zero cross-tab resets)
#   - Asynchronous background simulation + progressive step polling
#   - Thread-safe RNG and single-pass feature scaling
# =============================================================

import json
import os
import random
import threading
import time
import traceback
from pathlib import Path

import numpy as np
from flask import Blueprint, jsonify, request

import config
from temporal_dataset import generate_sequence, get_temporal_train_val_test_split
from temporal_features import (
    METRICS,
    WINDOWS,
    _SLOPE_WEIGHTS,
    extract_features_dataset,
)
from decision_engine import generate_explanation, get_recommended_action, get_risk_level
from healer import decide_and_heal, log_action
from root_cause import determine_root_cause
from xai_explainer import get_feature_attributions

api_bp = Blueprint("api", __name__)

ARTIFACT_PATH = Path(__file__).with_name("model_artifact_seed42.json")

SCENARIO_MAP = {
    "normal": "normal_stable",
    "normal_stable": "normal_stable",
    "normal_variable": "normal_variable",
    "cpu_spike": "cpu_sudden_failure",
    "cpu": "cpu_sudden_failure",
    "cpu_sudden_failure": "cpu_sudden_failure",
    "cpu_gradual_failure": "cpu_gradual_failure",
    "memory_leak": "memory_gradual_leak",
    "memory": "memory_gradual_leak",
    "memory_gradual_leak": "memory_gradual_leak",
    "disk_full": "disk_gradual_exhaustion",
    "disk": "disk_gradual_exhaustion",
    "disk_gradual_exhaustion": "disk_gradual_exhaustion",
    "network_issue": "network_degradation",
    "network": "network_degradation",
    "network_degradation": "network_degradation",
    "combined": "combined_gradual_failure",
    "combined_gradual_failure": "combined_gradual_failure",
}


class LoadedStandardScaler:
    """Lightweight NumPy drop-in matching fitted sklearn.preprocessing.StandardScaler."""

    def __init__(self, mean_, scale_):
        self.mean_ = np.asarray(mean_, dtype=np.float64)
        self.scale_ = np.asarray(scale_, dtype=np.float64)

    def transform(self, X):
        arr = np.asarray(X, dtype=np.float64)
        return (arr - self.mean_) / self.scale_


class LoadedLogisticRegression:
    """Lightweight NumPy drop-in matching binary sklearn.linear_model.LogisticRegression."""

    def __init__(self, coef_, intercept_, classes_):
        self.coef_ = np.asarray(coef_, dtype=np.float64).reshape(1, -1)
        self.intercept_ = np.asarray([intercept_], dtype=np.float64)
        self.classes_ = np.asarray(classes_, dtype=np.int64)

    def decision_function(self, X):
        arr = np.asarray(X, dtype=np.float64)
        return arr @ self.coef_[0] + self.intercept_[0]

    def predict_proba(self, X):
        logits = self.decision_function(X)
        # Clip to avoid overflow in exp for extreme inputs while keeping exact standard range
        logits = np.clip(logits, -500.0, 500.0)
        p1 = 1.0 / (1.0 + np.exp(-logits))
        return np.column_stack((1.0 - p1, p1))

    def predict(self, X):
        return (self.decision_function(X) >= 0.0).astype(np.int64)


# --- Global Model State (Loaded once, shared read-only across threads) ---
_model_init_lock = threading.Lock()
_model = None
_scaler = None
_fcols = None

# --- Backward-Compatible Default Session Globals (preserved for existing unit tests) ---
_api_lock = threading.Lock()
_temporal_history = []
_scenario_state = {
    "scenario": None,
    "sequence": [],
    "index": 0,
}
_last_healing = None

# --- Per-Session State Store (Isolates concurrent browser tabs) ---
MAX_SESSIONS = 128
SESSION_TTL_SEC = 1800.0
_sessions_guard = threading.Lock()
_sessions = {
    "default": {
        "sid": "default",
        "lock": _api_lock,
        "history": _temporal_history,
        "state": _scenario_state,
        "last_healing": None,
        "high_streak": 0,
        "escalated_cat": None,
        "job": None,
        "run_counter": 0,
        "last_access": time.monotonic(),
    }
}


def is_model_ready() -> bool:
    """Return whether the trained temporal classifier and scaler are loaded in memory."""
    return _model is not None and _scaler is not None and _fcols is not None


def _sanitize_sid(raw_sid) -> str:
    if not raw_sid:
        return "default"
    cleaned = "".join(ch for ch in str(raw_sid)[:64] if ch.isalnum() or ch in ("-", "_"))
    return cleaned or "default"


def _evict_stale_sessions(now: float):
    """Bound session memory on free-tier hosting by evicting expired non-default sessions."""
    expired = [
        k for k, v in _sessions.items()
        if k != "default" and (now - v["last_access"]) > SESSION_TTL_SEC
    ]
    for k in expired:
        job = _sessions[k].get("job")
        if job:
            job["cancelled"] = True
        _sessions.pop(k, None)

    if len(_sessions) > MAX_SESSIONS:
        oldest = sorted(
            ((k, v["last_access"]) for k, v in _sessions.items() if k != "default"),
            key=lambda item: item[1],
        )
        for k, _ in oldest[: len(_sessions) - MAX_SESSIONS]:
            job = _sessions[k].get("job")
            if job:
                job["cancelled"] = True
            _sessions.pop(k, None)


def _get_session(raw_sid=None):
    sid = _sanitize_sid(raw_sid)
    now = time.monotonic()
    with _sessions_guard:
        if sid in _sessions:
            sess = _sessions[sid]
            sess["last_access"] = now
            return sess
        _evict_stale_sessions(now)
        sess = {
            "sid": sid,
            "lock": threading.Lock(),
            "history": [],
            "state": {"scenario": None, "sequence": [], "index": 0},
            "last_healing": None,
            "high_streak": 0,
            "escalated_cat": None,
            "job": None,
            "run_counter": 0,
            "last_access": now,
        }
        _sessions[sid] = sess
        return sess


def init_api_model(force_retrain: bool = False):
    """
    Load the deterministic Phase 3C Seed-42 model once at startup.
    Reads pre-fitted Seed-42 weights in ~2 ms without importing scikit-learn;
    falls back cleanly to lazy sklearn training if artifact is missing or force_retrain=True.
    """
    global _model, _scaler, _fcols
    if not force_retrain and is_model_ready():
        return

    with _model_init_lock:
        if not force_retrain and is_model_ready():
            return

        if not force_retrain and ARTIFACT_PATH.exists():
            try:
                with open(ARTIFACT_PATH, "r", encoding="utf-8") as f:
                    art = json.load(f)
                _fcols = list(art["feature_cols"])
                _scaler = LoadedStandardScaler(art["scaler_mean"], art["scaler_scale"])
                _model = LoadedLogisticRegression(art["coef"], art["intercept"], art["classes"])
                print("[api] Loaded cached Phase 3C Logistic Regression artifact (Seed 42).")
                return
            except Exception as exc:
                print(f"[api] Artifact load failed ({exc}); falling back to fresh training...")

        from sklearn.linear_model import LogisticRegression
        from sklearn.preprocessing import StandardScaler

        print("[api] Training Phase 3C Logistic Regression model...")
        raw_tr, _raw_va, _raw_te = get_temporal_train_val_test_split(
            n_train=120, n_val=30, n_test=30, random_seed=42
        )
        feat_tr = extract_features_dataset(raw_tr)

        meta = {
            "sequence_id",
            "timestep",
            "timestamp",
            "scenario",
            "failure_status",
            "target_failure_within_10",
            "failure_start_index",
        }
        _fcols = [k for k in feat_tr[0].keys() if k not in meta]

        Xtr = np.array([[r[c] for c in _fcols] for r in feat_tr], dtype=np.float64)
        ytr = np.array([r["target_failure_within_10"] for r in feat_tr], dtype=np.int64)

        _scaler = StandardScaler()
        Xtr_s = _scaler.fit_transform(Xtr)

        _model = LogisticRegression(C=1.0, max_iter=2000, random_state=42, class_weight="balanced")
        _model.fit(Xtr_s, ytr)
        print("[api] Model trained and ready.")


def extract_live_features(history):
    """Extract 45 rolling temporal features for the trailing window (optimized single-pass NumPy)."""
    row_feat = {}
    n = len(history)
    current_row = history[-1]

    for metric in METRICS:
        arr = np.fromiter((row[metric] for row in history), dtype=np.float64, count=n)
        curr_val = float(current_row[metric])
        row_feat[f"{metric}_current"] = curr_val

        for w in WINDOWS:
            sub = arr[-w:]
            mean_val = float(sub.mean())
            delta_val = float(sub[-1] - sub[0])
            weights = _SLOPE_WEIGHTS.get(w)
            slope_val = float(sub @ weights) if weights is not None else 0.0
            std_val = float(np.sqrt(np.mean((sub - mean_val) ** 2)))

            row_feat[f"{metric}_mean_{w}"] = round(mean_val, 4)
            row_feat[f"{metric}_delta_{w}"] = round(delta_val, 4)
            row_feat[f"{metric}_slope_{w}"] = round(slope_val, 4)
            row_feat[f"{metric}_std_{w}"] = round(std_val, 4)

    return row_feat


def _generate_scenario_sequence(actual_scenario: str):
    if actual_scenario == "normal_stable":
        rng = random.Random(2096)
        return generate_sequence(actual_scenario, f"live_{actual_scenario}", seq_len=100, rng=rng)
    rng = random.Random(42)
    return generate_sequence(actual_scenario, f"live_{actual_scenario}", seq_len=25, rng=rng)


def _step_session(sess, scenario: str, actual_scenario: str, reset_before: bool = False):
    """Advance one temporal step within an isolated session and compute prediction, XAI, and healing."""
    global _last_healing
    history = sess["history"]
    state = sess["state"]

    # Detect external unit test reset on default session (_temporal_history.clear / state reset)
    if state["scenario"] is None or (len(history) == 0 and state["index"] > 0):
        sess["last_healing"] = None
        sess["high_streak"] = 0
        sess["escalated_cat"] = None

    if (
        reset_before
        or state["scenario"] != actual_scenario
        or state["index"] >= len(state["sequence"])
    ):
        state["sequence"] = _generate_scenario_sequence(actual_scenario)
        state["scenario"] = actual_scenario
        state["index"] = 0
        history.clear()
        sess["last_healing"] = None
        sess["high_streak"] = 0
        sess["escalated_cat"] = None

    current_telemetry = state["sequence"][state["index"]]
    state["index"] += 1
    history.append(current_telemetry)

    if len(history) > 10:
        del history[:-10]

    last_healing = sess["last_healing"]
    if sess["sid"] == "default":
        _last_healing = last_healing

    # Warm-up steps 1-9
    if len(history) < 10:
        return {
            "scenario": scenario,
            "telemetry": current_telemetry,
            "prediction": {
                "label": 0,
                "risk_score": 0.0,
                "risk_level": "WARMING_UP",
                "status": "WARMING_UP",
                "buffer_count": len(history),
                "buffer_target": 10,
            },
            "xai": {"top_features": []},
            "root_cause": {"category": "N/A", "evidence_score": 0.0, "supporting_features": []},
            "decision": {
                "recommended_action": "Wait for telemetry buffer to fill",
                "reason": "Insufficient temporal history",
            },
            "healing": {"status": "Skipped", "action": "None", "verification": "N/A"},
            "last_healing": last_healing,
            "label": "NORMAL",
            "metrics": dict(current_telemetry, latency_ms=25.0),
            "score": 0.0,
            "explanation": "Warming up 10-step temporal buffer.",
            "actions": [],
            "recovery_mode": "simulation_only",
        }

    # Feature extraction + Single-pass scale & prediction
    live_features = extract_live_features(history)
    raw_vector = np.array([[live_features[c] for c in _fcols]], dtype=np.float64)
    scaled_vector = _scaler.transform(raw_vector)

    prob = float(_model.predict_proba(scaled_vector)[0, 1])
    label = 1 if prob >= 0.5 else 0
    risk_level = get_risk_level(prob)

    # Exact linear XAI reuse pre-scaled vector
    attributions = get_feature_attributions(
        _model, _scaler, _fcols, live_features, scaled_vector=scaled_vector
    )

    root_cause, evidence_scores = determine_root_cause(attributions)
    if risk_level == "LOW":
        root_cause = "No Active Failure"
    elif risk_level == "MEDIUM":
        root_cause = "Elevated Variance"
    recommended_action = get_recommended_action(root_cause)
    explanation = generate_explanation(prob, root_cause, attributions)

    if risk_level in ("HIGH", "CRITICAL"):
        sess["high_streak"] = sess.get("high_streak", 0) + 1
    else:
        sess["high_streak"] = 0

    # Require 3 consecutive HIGH evaluations (>=0.60) to suppress isolated Gaussian noise
    # spikes, while triggering immediately on CRITICAL (>=0.85) saturation.
    trigger_healing = (
        risk_level == "CRITICAL"
        or (risk_level == "HIGH" and sess["high_streak"] >= 3)
    )

    healing_status = "Skipped"
    action_taken = "None"
    verification = "N/A"
    evidence_before = None
    evidence_after = None

    if last_healing is not None:
        healing_status = last_healing["status"]
        action_taken = last_healing["action"]
        verification = last_healing["verification"]
        evidence_before = last_healing["evidence"]["before"]
        evidence_after = last_healing["evidence"]["after"]
        if (
            verification == "NOT_RECOVERED"
            and risk_level in ("HIGH", "CRITICAL")
            and root_cause not in ("No Active Failure", "Elevated Variance")
            and recommended_action != action_taken
            and sess.get("escalated_cat") != root_cause
        ):
            sess["escalated_cat"] = root_cause
            log_action(
                f"ESCALATION: Initial action '{action_taken}' NOT_RECOVERED; "
                f"multi-step escalation identified '{root_cause}' -> Recommended: {recommended_action}",
                quiet=True,
            )
    elif trigger_healing:
        evidence_before = {
            "risk_score": round(prob, 4),
            "risk_level": risk_level,
            "label": label,
        }

        decide_and_heal(recommended_action, quiet=True)
        action_taken = recommended_action
        healing_status = "Executed"

        # Simulated post-mitigation verification using thread-local RNG
        if actual_scenario == "network_degradation":
            v_rng = random.Random(42)
            recovered_seq = generate_sequence("normal_stable", "post_healing_verify", seq_len=10, rng=v_rng)
        elif actual_scenario == "combined_gradual_failure":
            v_rng = random.Random(42)
            recovered_seq = generate_sequence("combined_gradual_failure", "post_healing_verify", seq_len=10, rng=v_rng)
        else:
            v_rng = random.Random(2026)
            recovered_seq = generate_sequence("normal_stable", "post_healing_verify", seq_len=10, rng=v_rng)

        post_features = extract_live_features(recovered_seq)
        raw_vector_post = np.array([[post_features[c] for c in _fcols]], dtype=np.float64)
        scaled_post = _scaler.transform(raw_vector_post)
        prob_post = float(_model.predict_proba(scaled_post)[0, 1])
        label_post = 1 if prob_post >= 0.5 else 0
        risk_level_post = get_risk_level(prob_post)

        evidence_after = {
            "risk_score": round(prob_post, 4),
            "risk_level": risk_level_post,
            "label": label_post,
        }

        if risk_level_post == "LOW":
            verification = "RECOVERED"
        elif risk_level_post in ("HIGH", "CRITICAL"):
            verification = "NOT_RECOVERED"
        else:
            verification = "INCONCLUSIVE"

        last_healing = {
            "status": "Executed",
            "action": action_taken,
            "verification": verification,
            "evidence": {
                "before": evidence_before,
                "after": evidence_after,
            },
            "timestep": current_telemetry.get("timestep", state["index"]),
        }
        sess["last_healing"] = last_healing
        if sess["sid"] == "default":
            _last_healing = last_healing

        if verification in ("RECOVERED", "INCONCLUSIVE"):
            rec_rng = random.Random(2096)
            norm_seq = generate_sequence("normal_stable", f"recovered_{actual_scenario}", seq_len=100, rng=rec_rng)
            # Rebase disk random walk cleanly onto recovered_seq's ending disk value
            # so splicing post-recovery telemetry into history does not create a fake ~20% disk cliff.
            cur_disk = recovered_seq[-1]["disk_percent"]
            disk_walk_rng = random.Random(2096)
            for item in norm_seq:
                cur_disk = round(max(0.0, min(100.0, cur_disk + disk_walk_rng.gauss(0.0, 0.5))), 4)
                item["disk_percent"] = cur_disk

            state["sequence"] = state["sequence"][: state["index"]] + norm_seq
            history.clear()
            history.extend(recovered_seq)
            sess["high_streak"] = 0
        else:
            # NOT_RECOVERED: keep trailing history intact so ongoing outage monitoring stays live
            sess["high_streak"] = 0

    return {
        "scenario": scenario,
        "telemetry": current_telemetry,
        "prediction": {
            "label": label,
            "risk_score": round(prob, 4),
            "risk_level": risk_level,
            "status": "LIVE",
            "buffer_count": len(history),
            "buffer_target": 10,
        },
        "xai": {
            "method": "Logistic Regression Linear Coefficient Attribution",
            "top_features": attributions[:5],
        },
        "root_cause": {
            "category": root_cause,
            "evidence_scores": evidence_scores,
            "explanation_text": explanation,
        },
        "decision": {
            "recommended_action": recommended_action,
            "reason": (
                f"Initial action ({last_healing['action']}) did not recover; active outage escalated to {root_cause}"
                if (last_healing is not None and verification == "NOT_RECOVERED" and risk_level in ("HIGH", "CRITICAL"))
                else (
                    "Risk thresholds exceeded for category"
                    if (trigger_healing or last_healing is not None)
                    else (
                        f"Elevated risk observed ({sess['high_streak']}/3 consecutive HIGH checks before autonomous action)"
                        if risk_level == "HIGH"
                        else "Monitoring normal variance"
                    )
                )
            ),
        },
        "healing": {
            "status": healing_status,
            "action": action_taken,
            "verification": verification,
            "evidence": (
                {"before": evidence_before, "after": evidence_after}
                if evidence_before
                else None
            ),
        },
        "last_healing": last_healing,
        "label": "ANOMALY" if label == 1 else "NORMAL",
        "metrics": dict(current_telemetry, latency_ms=220.0 if "network" in scenario else 25.0),
        "score": round(prob, 4),
        "explanation": explanation,
        "actions": (
            [{"action": recommended_action, "reason": "Model risk threshold exceeded"}]
            if (trigger_healing or risk_level == "CRITICAL")
            else []
        ),
        "recovery_mode": "simulation_only",
    }


def _simulation_worker(sess, job, max_steps: int):
    """Run full sequence progression asynchronously on a background thread without artificial sleeps."""
    t_start = time.perf_counter()
    try:
        init_api_model()
        scenario = job["scenario"]
        actual_scenario = job["actual_scenario"]
        post_heal_countdown = None

        for step_idx in range(max_steps):
            if job["cancelled"]:
                job["status"] = "cancelled"
                return

            with sess["lock"]:
                if job["cancelled"]:
                    job["status"] = "cancelled"
                    return
                step_payload = _step_session(sess, scenario, actual_scenario, reset_before=(step_idx == 0))

            with job["lock"]:
                job["steps"].append(step_payload)

            if actual_scenario != "normal_stable":
                if post_heal_countdown is None and step_payload["healing"]["status"] == "Executed":
                    # Stream 2 verification frames after RECOVERED/INCONCLUSIVE healing;
                    # for NOT_RECOVERED, stream the remaining sequence so escalation is visible.
                    if step_payload["healing"]["verification"] != "NOT_RECOVERED":
                        post_heal_countdown = 2
                elif post_heal_countdown is not None:
                    post_heal_countdown -= 1
                    if post_heal_countdown <= 0:
                        break
            else:
                # Normal baseline: complete clean 15-step warm-up + live observation progression
                if step_idx + 1 >= min(max_steps, 15):
                    break

        with job["lock"]:
            job["elapsed_ms"] = round((time.perf_counter() - t_start) * 1000.0, 2)
            job["status"] = "completed"
    except Exception as exc:
        traceback.print_exc()
        with job["lock"]:
            job["elapsed_ms"] = round((time.perf_counter() - t_start) * 1000.0, 2)
            job["error"] = str(exc)
            job["status"] = "error"


@api_bp.route("/api/scan", methods=["GET"])
def api_scan():
    """
    Single-step API endpoint (backward-compatible for unit tests & live polling).
    Supports optional ?sid=<tab_id> for complete per-tab state isolation.
    """
    init_api_model()
    scenario = request.args.get("scenario", "normal")
    if scenario not in SCENARIO_MAP:
        return jsonify({"error": f"Unsupported scenario: '{scenario}'."}), 400
    actual_scenario = SCENARIO_MAP[scenario]
    sess = _get_session(request.args.get("sid"))

    with sess["lock"]:
        try:
            payload = _step_session(sess, scenario, actual_scenario)
            return jsonify(payload)
        except Exception as exc:
            traceback.print_exc()
            err_data = {"error": "Backend exception", "message": str(exc)}
            if config.DEBUG:
                err_data["traceback"] = traceback.format_exc()
            return jsonify(err_data), 500


@api_bp.route("/api/simulate/start", methods=["POST"])
def api_simulate_start():
    """
    Start an asynchronous, non-blocking simulation run for a specific tab session (sid).
    Returns immediately with run_id while genuine step computation runs in background.
    """
    init_api_model()
    body = request.get_json(silent=True) or {}
    scenario = body.get("scenario") or request.args.get("scenario", "normal")
    sid_raw = body.get("sid") or request.args.get("sid")
    try:
        max_steps = min(max(int(body.get("max_steps", 25)), 10), 40)
    except (TypeError, ValueError):
        max_steps = 25

    if scenario not in SCENARIO_MAP:
        return jsonify({"error": f"Unsupported scenario: '{scenario}'."}), 400
    actual_scenario = SCENARIO_MAP[scenario]
    sess = _get_session(sid_raw)

    with sess["lock"]:
        prev_job = sess.get("job")
        if prev_job is not None:
            prev_job["cancelled"] = True

        sess["run_counter"] += 1
        run_id = sess["run_counter"]
        job = {
            "run_id": run_id,
            "scenario": scenario,
            "actual_scenario": actual_scenario,
            "status": "running",
            "steps": [],
            "error": None,
            "elapsed_ms": None,
            "cancelled": False,
            "lock": threading.Lock(),
        }
        sess["job"] = job

    worker = threading.Thread(
        target=_simulation_worker,
        args=(sess, job, max_steps),
        name=f"sim-{sess['sid']}-{run_id}",
        daemon=True,
    )
    worker.start()

    return (
        jsonify({
            "sid": sess["sid"],
            "run_id": run_id,
            "scenario": scenario,
            "status": "running",
        }),
        202,
    )


@api_bp.route("/api/simulate/status", methods=["GET"])
def api_simulate_status():
    """
    Return incremental newly completed simulation steps starting at index `since`.
    """
    sess = _get_session(request.args.get("sid"))
    try:
        since = max(int(request.args.get("since", 0)), 0)
    except (TypeError, ValueError):
        since = 0
    req_run_id = request.args.get("run_id")

    with sess["lock"]:
        job = sess.get("job")

    if job is None:
        return jsonify({"error": "No active simulation found for session."}), 404

    if req_run_id is not None:
        try:
            if int(req_run_id) != job["run_id"]:
                return jsonify({
                    "sid": sess["sid"],
                    "run_id": job["run_id"],
                    "superseded": True,
                    "status": "cancelled",
                    "steps": [],
                    "next_index": 0,
                    "total_steps": 0,
                }), 200
        except ValueError:
            pass

    with job["lock"]:
        steps_slice = job["steps"][since:]
        total = len(job["steps"])
        status = job["status"]
        err = job["error"]
        elapsed_ms = job["elapsed_ms"]

    return jsonify({
        "sid": sess["sid"],
        "run_id": job["run_id"],
        "scenario": job["scenario"],
        "status": status,
        "since": since,
        "next_index": total,
        "total_steps": total,
        "elapsed_ms": elapsed_ms,
        "error": err,
        "steps": steps_slice,
    })
