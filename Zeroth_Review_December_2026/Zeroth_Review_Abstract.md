# Zeroth Review Project Abstract (Course 23CS2999)

**Project Title:** Explainable-AI-Powered Self-Healing Cloud Applications  
**Course:** 23CS2999 – Project (Full Semester Project: `03.12.2026` to `20.04.2027`)  
**Student:** Rahul TS (`URK23CS1135`)  
**Project Guide:** Dr. S. Shirly, Assistant Professor, Division of Computer Science and Engineering  
**Institution:** Karunya Institute of Technology and Sciences, Coimbatore, Tamil Nadu, India  

---

## Abstract (Updated for Zeroth Review — December 2026)

Cloud-native applications require continuous resilience against resource exhaustion modes such as CPU spikes, gradual memory leaks, disk saturation, and network degradation. Conventional threshold-based monitoring reacts only after critical operational limits are breached and provides limited diagnostic context regarding underlying multi-metric trajectories, while black-box machine learning predictors lack transparent justifications needed for operators to trust automated recovery. Building upon the Odd-Semester (`19CS2009`) prototype baseline (*Explainable AI-Driven Autonomous Self-Healing Cloud Management Platform*), this project develops and enhances **Explainable-AI-Powered Self-Healing Cloud Applications** across an integrated ten-stage closed-loop architecture: telemetry ingestion, snapshot anomaly detection, 10-timestep sliding-window buffering, 45-feature leak-free temporal engineering, predictive failure-risk classification, deterministic linear coefficient attribution ($c_i = z_i \cdot w_i$), heuristic failure-category evidence scoring, rule-based decision selection, simulated remediation, and post-recovery model-based verification.

In the Odd-Semester preparation benchmark evaluated over 180 sequence-isolated synthetic trajectories (7,380 supervised rows across eight scenario profiles), unsupervised Isolation Forest achieved an F1-score of `0.760` (`0.826` recall) on snapshot detection, whereas regularized temporal Logistic Regression attained a 5-seed mean F1-score of `0.692 ± 0.036` and ROC-AUC of `0.813 ± 0.021` on 10-step ahead early warning—substantially outperforming static threshold prediction (`0.156 ± 0.054` F1) and providing a mean warning lead time of `18.06` timesteps across 18 evaluated failure sequences. Logistic Regression was retained for operational integration because it enables exact, approximation-free linear attribution without sampling variance, paired with conservative three-state post-recovery verification (`RECOVERED`, `INCONCLUSIVE`, `NOT_RECOVERED`) deployed via a public Flask/Gunicorn prototype dashboard. During the Even-Semester (`23CS2999`) enhancement phase (`Dec 2026 – Apr 2027`), this work will extend validation from controlled synthetic streams to public cloud infrastructure trace benchmarks (e.g., Alibaba/Google/Azure traces), evaluate deep temporal and drift-aware baselines, transition string-logged simulated recovery into a safe containerized/sandboxed remediation testbed with rollback verification, and prepare an extended Scopus/Web of Science-indexed journal manuscript.

---

### Notes on Existing Abstracts (Audit Summary)
1. **Conference Paper Abstract (`01_PAPER_CURRENT/main.tex` / `main_final.pdf`):** Already technically accurate, academically appropriate, and 100% consistent with verified JSON results. Retained unchanged as your Odd-Semester conference submission baseline.
2. **Legacy Mini-Project Abstract (`XAI_Self_Healing_Report.docx snrahullls (1).pdf`, April 2026):** Outdated (covers only the older 5-stage mini-project with 50-sample estimates and carries a `URK23CS11135` typo). Do not reuse for the 2026–2027 Full Semester Project.
