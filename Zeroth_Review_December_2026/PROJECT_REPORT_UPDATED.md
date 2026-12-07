# Project Report (Corrected Baseline Copy for Zeroth Review): Explainable-AI-Powered Self-Healing Cloud Applications

**Student:** Rahul TS (`URK23CS1135`)  
**Project Guide:** Dr. S. Shirly (Assistant Professor, Division of CSE)  
**Course:** 23CS2999 – Project (Enhancement Continuation of Odd-Semester `19CS2009` Baseline)  
**Status:** Verified Odd-Semester Working Prototype & Live Public Demo (`https://xai-cloud-platform.onrender.com`); Scheduled for Even-Semester Enhancement (`03.12.2026 – 20.04.2027`)  

> **Audit Correction Note:** This copy preserves the structure of the workspace `PROJECT_REPORT.md` without modifying the original file, correcting only technical mismatches found against the implemented Python codebase (`temporal_features.py`, `decision_engine.py`, `root_cause.py`, `api.py`) and verified JSON outputs (`results/evaluation_audit.json`, `results/predictive_model_results.json`, `results/evaluation_results.json`, `results/early_warning_results.json`).

---

## Executive Summary

Cloud systems face diverse operational degradation modes including CPU saturation spikes, gradual memory leaks, disk exhaustion, and cascading network degradation. Traditional reactive monitoring relies on static threshold alerts that trigger only after acute service degradation occurs, while opaque black-box machine learning models do not give operators transparent rationales to audit automated actions.

This project implements and evaluates an end-to-end, explainable, and predictive self-healing cloud prototype deployed via Flask/Gunicorn. It integrates a **10-stage sequential processing pipeline** that ingests five raw telemetry streams (`cpu_percent`, `memory_percent`, `disk_percent`, `net_bytes_sent_rate`, `net_bytes_recv_rate`), provides snapshot anomaly detection via Isolation Forest, buffers observations across a 10-timestep sliding window, derives 45 leak-free rolling temporal features, forecasts 10-step ahead failure risk via balanced Logistic Regression (`C=1.0`, `random_state=42`), computes deterministic linear coefficient attributions ($c_i = z_i \cdot w_i$), infers likely failure categories via normalized positive evidence scoring, selects rule-based simulated recovery actions, and performs conservative closed-loop post-healing model verification (`RECOVERED`, `INCONCLUSIVE`, or `NOT_RECOVERED`).

---

## 1. System Architecture & 10-Stage Pipeline

The prototype connects modular Python components (`monitor.py`, `temporal_dataset.py`, `detector.py`, `temporal_features.py`, `xai_explainer.py`, `root_cause.py`, `decision_engine.py`, `healer.py`, `api.py`, `dashboard.py`, `wsgi.py`):

1. **Telemetry Ingestion:** Controlled synthetic sequence profiles (plus optional host `psutil` snapshot collector).
2. **Snapshot Anomaly Detection (`detector.py`):** Unsupervised `StandardScaler + IsolationForest` (`n_estimators=100`) on instantaneous 5-D telemetry.
3. **Temporal Buffer Management (`api.py`):** Trailing 10-timestep FIFO sliding window (steps `1–9` report `WARMING_UP`).
4. **Temporal Feature Extraction (`temporal_features.py`):** Constructs **45 leak-free rolling features** across windows $W \in \{5, 10\}$ for the 5 telemetry channels:
   - Current instantaneous values ($5$ features): $x_t$
   - Rolling means ($10$ features): $\mu_{w=5}, \mu_{w=10}$
   - Rolling deltas ($10$ features): $x_t - x_{t-w+1}$
   - Rolling linear regression slopes ($10$ features): $\text{Cov}(t, x) / \text{Var}(t)$
   - Rolling standard deviations ($10$ features): $\sigma_{w=5}, \sigma_{w=10}$
5. **Failure Risk Prediction (`api.py`):** `StandardScaler` + balanced `LogisticRegression` (`C=1.0`, `max_iter=2000`, `random_state=42`) trained on the 120-sequence training partition (`4,920` rows).
6. **Deterministic Coefficient Attribution (`xai_explainer.py`):** Closed-form linear contribution $c_i = z_i \cdot w_i$ (no LIME/SHAP sampling approximations).
7. **Likely Failure Category Inference (`root_cause.py`):** Aggregates and normalizes strictly positive attributions across `CPU`, `Memory`, `Disk`, and `Network` dimensions.
8. **Autonomous Decision Logic (`decision_engine.py`):** Triggers remediation when predicted failure probability reaches `HIGH` ($\ge 0.60$) or `CRITICAL` ($\ge 0.85$).
9. **Simulated Recovery (`healer.py`):** Logs targeted simulated action strings to `recovery_log.txt` (zero live cloud/OS mutations).
10. **Post-Recovery Model Verification (`api.py`):** Evaluates a 10-step synthetic post-mitigation proxy sequence with the same trained classifier before resetting the temporal buffer.

### 1.1 Forward-Looking Target Label Definition (`temporal_features.py`)
The supervised prediction target strictly excludes the current timestep $t$ to prevent target circularity:
$$\text{target\_failure\_within\_10}_t = \mathbb{I}\left(\exists\, h \in \{1, \dots, 10\} : \text{failure\_status}_{t+h} = 1\right)$$

---

## 2. Experimental Dataset & Split Integrity

Verified directly from `results/evaluation_audit.json` and `temporal_dataset.py`:
- **Total Sequences:** `180` independent 60-timestep sequences across **8 scenario profiles** (`normal_stable`, `normal_variable`, `cpu_sudden_failure`, `cpu_gradual_failure`, `memory_gradual_leak`, `disk_gradual_exhaustion`, `network_degradation`, `combined_gradual_failure`).
- **Sequence-Isolated Partitions:**
  - **Training Set:** `120` sequences (`4,920` supervised rows)
  - **Validation Set:** `30` sequences (`1,230` supervised rows)
  - **Test Set:** `30` sequences (`1,230` supervised rows)
  - **Total Supervised Rows (after 9-step warm-up drop and 10-step horizon censoring):** **`7,380` rows** ($180 \times 41 = 7,380$). Zero sequence overlap verified.

---

## 3. Verified Evaluation Results

### 3.1 Snapshot Anomaly Detection (`results/evaluation_results.json`, 400 test samples, seed 42)
- **Threshold Baseline (`>85%`):** Accuracy `0.903`, Precision `1.000`, Recall `0.435`, **F1 `0.606`**, FPR `0.000`
- **Isolation Forest Pipeline:** Accuracy `0.910`, Precision `0.704`, Recall `0.826`, **F1 `0.760`**, FPR `0.073`

### 3.2 Temporal Early-Warning Comparison (`results/predictive_model_results.json`, 5-Seed Mean ± Std)

| Model Architecture | Mean Precision | Mean Recall | Mean F1-Score | Mean ROC-AUC | Mean PR-AUC | Interpretability |
|:-------------------|:--------------:|:-----------:|:-------------:|:------------:|:-----------:|:-----------------|
| **Majority Baseline** | `0.380 ± 0.193` | `0.800 ± 0.400` | `0.514 ± 0.259` | `—` | `—` | Trivial baseline |
| **Threshold Baseline (>85%)** | `0.997 ± 0.006` | `0.086 ± 0.031` | `0.156 ± 0.054` | `—` | `—` | Heuristic rule, misses incipient drift |
| **Logistic Regression (Selected)** | **`0.730 ± 0.049`** | **`0.661 ± 0.050`** | **`0.692 ± 0.036`** | **`0.813 ± 0.021`** | **`0.840 ± 0.027`** | **Exact closed-form ($c_i = z_i \cdot w_i$)** |
| **Random Forest** | `0.805 ± 0.047` | `0.620 ± 0.057` | `0.696 ± 0.021` | `0.819 ± 0.005` | `0.847 ± 0.017` | Requires post-hoc approximation |
| **Gradient Boosting** | `0.747 ± 0.137` | `0.701 ± 0.127` | `0.699 ± 0.030` | `0.826 ± 0.013` | `0.852 ± 0.025` | Requires post-hoc approximation |

- **Early-Warning Lead Time (`results/early_warning_results.json`):** Across `18` qualifying test failure sequences, mean lead time = **`18.06` timesteps** (median `16.0`, min `4`, max `33`).
- **Model Selection Rationale:** Random Forest, Gradient Boosting, and Logistic Regression perform within random-seed variance on F1 (`0.692–0.699`). Logistic Regression was selected for system integration because its linear weights guarantee exact, deterministic local explanations at negligible latency.

---

## 4. XAI, Decision Mapping & Post-Healing Verification

- **Deterministic Linear Attribution (`xai_explainer.py`):** Computes $c_i = \left(\frac{x_i - \mu_i}{\sigma_i}\right) w_i$ using the training `StandardScaler` parameters and learned weights, reporting top 5 signed contributors.
- **Likely Failure Category (`root_cause.py`):** Normalizes strictly positive domain contributions (`CPU`, `Memory`, `Disk`, `Network`); selects a single resource if dominant (`>0.45` and margin `>0.15`), `Combined Failure` (`>0.30` and runner-up `>0.25`), or `Unknown / Mixed`. Note: reflects correlated model focus, not counterfactual causal proof.
- **Decision & Action Mapping (`decision_engine.py`):**
  - Risk tiers: `LOW` (`< 0.30`), `MEDIUM` (`0.30 – 0.59`), `HIGH` (`0.60 – 0.84`), `CRITICAL` (`>= 0.85`).
  - Actions:
    - **CPU Spike:** `Scale CPU / restart affected workload`
    - **Memory Leak:** `Restart affected service / reclaim memory`
    - **Disk Exhaustion:** `Clean temporary data / expand storage`
    - **Network Degradation:** `Check/restart network service / reroute where applicable`
    - **Combined Failure:** `Controlled recovery sequence + alert`
- **Verification Outcomes (`api.py`):** Post-healing risk `LOW` → `RECOVERED`; `MEDIUM` → `INCONCLUSIVE` (demonstrating conservative avoidance of overclaiming partial mitigation, e.g., Network `0.884 → 0.447` in paper Table VIII); `HIGH/CRITICAL` → `NOT_RECOVERED`.

---

## 5. Operations Dashboard & Even-Semester Roadmap (`23CS2999`)

- **Live Deployed Prototype:** `https://xai-cloud-platform.onrender.com` (`/healthz` health check, Simulation Lab scenarios, 8-step UI tracker, XAI waterfall bars, Verification comparison, and Event Timeline).
- **Documented Limitations:** Synthetic telemetry benchmarks; simulated remediation string logging; sudden step-function failures show lower early-warning sensitivity (`F1 = 0.529`); model retrained deterministically at startup (`Seed 42`); evidence scoring is non-causal.
- **Even-Semester Enhancement Plan (`Dec 2026 – Apr 2027`):** Real trace validation (Alibaba/Google/Azure datasets), LSTM/Transformer vs. LR benchmarking, sandboxed container recovery with rollback, drift adaptation, and Web of Science/Scopus International Journal submission.
