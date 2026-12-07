# Explainable AI-Driven Autonomous Self-Healing Cloud Management Platform (Phase 3E: Architecture)

## 1. Full Architecture
The system is built on a Flask backend providing a unified REST API (`/api/scan`), which is polled by a standalone HTML/JS frontend dashboard. 

## 2. Data Flow
`Live Simulated Telemetry (temporal_dataset)` → `Temporal Sliding Window Buffer` → `Feature Engineering (temporal_features)` → `Predictive Model (Logistic Regression)` → `XAI Attribution (xai_explainer)` → `Root-Cause Analysis (root_cause)` → `Decision Engine (decision_engine)` → `Simulated Healer (healer)` → `Dashboard Rendering`.

## 3. Temporal Feature Generation
The backend maintains a sliding window of 10 telemetry states. Once 10 states are buffered (`WARMING_UP` steps 1–9 complete), the system computes 45 leakage-free trailing rolling features (`current`, `mean`, `delta`, linear-regression `slope`, and `std` across windows `W ∈ {5, 10}`) trained to forecast failure within the strictly future horizon `[t+1, t+10]`.

## 4. Predictive Model Selection
Logistic Regression was selected as the primary integrated model because it provides competitive predictive performance together with transparent feature-level coefficient attribution. 
While aggregate Phase 3C results showed Gradient Boosting had slightly higher F1/ROC-AUC, Logistic Regression guarantees completely deterministic, mathematically verifiable explanations locally via `scaled_value * coefficient`.
The model is strictly configured with `C=1.0`, `class_weight='balanced'`, `StandardScaler()`, and deterministic seed `42`.

## 4b. API Model Loading & Determinism
The live API loads deterministic Seed-42 Logistic Regression weights and `StandardScaler` statistics from `model_artifact_seed42.json` once at initialization (with lazy scikit-learn fallback training on the isolated 120-sequence, 4,920-row training split when the artifact is absent). Validation and test sequences remain strictly excluded from training, and labels use the forward-looking `[t+1, t+10]` horizon.

## 5. XAI
Extracts mathematical feature attributions natively (`scaled feature value × model coefficient`) mapping precisely to the Logistic Regression model, preventing any disagreement between prediction and explanation.

## 6. Root-Cause Interpretation
Aggregates the positive XAI attributions by component groups (CPU, Memory, Disk, Network) to diagnose the most likely failure pattern causing the elevated model score.

## 7. Decision Engine
Classifies model probabilities into `LOW (< 0.30)`, `MEDIUM (0.30–0.59)`, `HIGH (0.60–0.84)`, and `CRITICAL (>= 0.85)`, maps `HIGH`/`CRITICAL` root causes to targeted simulated actions (while calmly labeling `< 0.60` baseline as `No Active Failure` / `Elevated Variance`), and triggers autonomous healing on `CRITICAL (>= 0.85)` or 3 consecutive `HIGH (>= 0.60)` readings.

## 8. Simulated Healing
Safely accepts the recommended action and simulates its execution by writing to the `recovery_log.txt` without destroying host resources or executing destructive shell commands.

## 9. Verification
Immediately following a simulated healing action, a 10-step post-mitigation sequence is re-evaluated through the same model: `LOW (< 0.30) -> RECOVERED`, `MEDIUM (0.30–0.59) -> INCONCLUSIVE`, and `HIGH/CRITICAL (>= 0.60) -> NOT_RECOVERED`. For `RECOVERED`/`INCONCLUSIVE`, post-recovery `norm_seq` rebases its `disk_percent` walk smoothly onto `recovered_seq` to prevent splice discontinuities; for `NOT_RECOVERED`, `history` remains intact so unrecovered outages continue streaming live and log multi-resource escalations truthfully. (Offline automated regression test suites in `tests/` are distinct from online simulated Recovery Verification.)

## 10. Dashboard/API Integration
The dashboard contains zero random number generators. It is fully stateless, merely rendering the highly structured JSON payloads provided by the `/api/scan` endpoint.

## 11. Safety Boundaries
The application is entirely sandboxed in simulation. Shell subprocesses are not used for scaling, restarts, or node deletion. 

## 12. Limitations
- **Controlled synthetic telemetry:** The dataset is artificially generated, limiting generalization to wild clouds.
- **Root-cause inference is not causal proof:** XAI points to correlated features, not mathematically proven mechanisms of action.
- **Sudden failures:** By design, un-signaled sudden CPU failures are extremely difficult to catch prior to the anomaly.
- **Simulated healing:** Simulating recovery does not prove that a production cluster would survive the same operation unharmed.
- **No production cloud deployment.** 

---
### Definitional Distinctions
- **Prediction:** "What is the model predicting?"
- **XAI:** "Which model inputs influenced the prediction?"
- **Root Cause:** "What failure category is most consistent with the evidence?"
- **Decision:** "What recovery action is recommended?"
- **Healing:** "What simulated recovery action was executed?"
- **Verification:** "Did the system observe evidence of recovery?"
