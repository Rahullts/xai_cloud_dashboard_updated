import numpy as np

METRICS = [
    "cpu_percent",
    "memory_percent",
    "disk_percent",
    "net_bytes_sent_rate",
    "net_bytes_recv_rate"
]

PREDICTION_HORIZON = 10
WINDOWS = [5, 10]

# Precomputed linear regression weights for fixed-length uniform windows x = [0, 1, ..., w-1]
# slope(y) = sum((x_i - x_mean) * y_i) / sum((x_i - x_mean)^2), mathematically identical to Cov(x,y)/Var(x, ddof=1)
_SLOPE_WEIGHTS = {}
for _w in WINDOWS:
    _x = np.arange(_w, dtype=np.float64)
    _xc = _x - np.mean(_x)
    _SLOPE_WEIGHTS[_w] = _xc / float(np.dot(_xc, _xc))

def _calculate_slope(y_values):
    """
    Fits a simple linear regression: y = slope * x + intercept
    over the given window of values. x is [0, 1, ..., len(y)-1].
    Returns the slope.
    """
    n = len(y_values)
    if n < 2:
        return 0.0
    weights = _SLOPE_WEIGHTS.get(n)
    if weights is not None:
        return float(np.dot(weights, y_values))
    x = np.arange(n, dtype=np.float64)
    xc = x - np.mean(x)
    denom = float(np.dot(xc, xc))
    if denom == 0.0:
        return 0.0
    return float(np.dot(xc, y_values) / denom)

def extract_features_from_sequence(sequence):
    """
    Given a list of dicts (a single sequence sorted by timestep),
    extracts rolling historical features and future targets.
    
    Warm-up: drops the first max(WINDOWS) - 1 rows.
    Censoring: drops the last PREDICTION_HORIZON rows.
    """
    seq_len = len(sequence)
    max_window = max(WINDOWS)
    
    # We can only extract features if we have enough data for warm-up + horizon
    if seq_len <= max_window + PREDICTION_HORIZON:
        return []

    t_start = max_window - 1
    t_end = seq_len - PREDICTION_HORIZON

    # Vectorize rolling statistics across the entire sequence in one pass per metric
    metric_arrays = {m: np.array([row[m] for row in sequence], dtype=np.float64) for m in METRICS}
    failure_arr = np.array([row["failure_status"] for row in sequence], dtype=np.int64)

    # Precompute window statistics indexed cleanly for t in [t_start, t_end)
    precomp = {}
    for m, arr in metric_arrays.items():
        m_stats = {}
        for w in WINDOWS:
            win_view = np.lib.stride_tricks.sliding_window_view(arr, w)
            # win_view[k] corresponds to ending index t = k + w - 1; slice starting at t_start is [t_start - w + 1 : t_end - w + 1]
            sub = win_view[t_start - w + 1 : t_end - w + 1]
            m_stats[w] = {
                "mean": np.mean(sub, axis=1),
                "delta": sub[:, -1] - sub[:, 0],
                "slope": sub @ _SLOPE_WEIGHTS[w],
                "std": np.std(sub, axis=1),
            }
        precomp[m] = m_stats

    # Future failure check over [t+1, t+PREDICTION_HORIZON]
    fut_view = np.lib.stride_tricks.sliding_window_view(failure_arr[1:], PREDICTION_HORIZON)
    fut_targets = (np.max(fut_view[t_start : t_end], axis=1) == 1).astype(int)

    features = []
    for idx, t in enumerate(range(t_start, t_end)):
        current_row = sequence[t]
        row_feat = {
            "sequence_id": current_row["sequence_id"],
            "timestep": current_row["timestep"],
            "timestamp": current_row["timestamp"],
            "scenario": current_row["scenario"],
            "failure_status": current_row["failure_status"], # Kept strictly as metadata
            "target_failure_within_10": int(fut_targets[idx])
        }
        for m in METRICS:
            row_feat[f"{m}_current"] = float(metric_arrays[m][t])
            ms = precomp[m]
            for w in WINDOWS:
                st_w = ms[w]
                row_feat[f"{m}_mean_{w}"] = round(float(st_w["mean"][idx]), 4)
                row_feat[f"{m}_delta_{w}"] = round(float(st_w["delta"][idx]), 4)
                row_feat[f"{m}_slope_{w}"] = round(float(st_w["slope"][idx]), 4)
                row_feat[f"{m}_std_{w}"] = round(float(st_w["std"][idx]), 4)
        features.append(row_feat)
        
    return features

def extract_features_dataset(dataset):
    """
    Given a dataset (list of all sequence rows),
    groups by sequence_id and extracts features independently.
    Returns a flat list of feature dicts.
    """
    from collections import defaultdict
    seq_groups = defaultdict(list)
    for row in dataset:
        seq_groups[row["sequence_id"]].append(row)
        
    all_features = []
    for seq_id, seq in seq_groups.items():
        # Ensure it's sorted by timestep just in case
        seq.sort(key=lambda x: x["timestep"])
        seq_feats = extract_features_from_sequence(seq)
        all_features.extend(seq_feats)
        
    return all_features

if __name__ == "__main__":
    from temporal_dataset import get_temporal_train_val_test_split
    df_train, df_val, df_test = get_temporal_train_val_test_split()
    
    train_features = extract_features_dataset(df_train)
    print(f"Extracted {len(train_features)} feature rows from train set.")
    
    if train_features:
        print("\nExample feature row:")
        for k, v in train_features[0].items():
            print(f"  {k}: {v}")
