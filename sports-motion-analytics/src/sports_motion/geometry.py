"""Geometric utilities. Y is vertical in these Motive exports."""
import numpy as np


def angle_at_joint(a, joint, b):
    """Included 3D angle at `joint`, in degrees (180=straight knee)."""
    u, v = np.asarray(a)-np.asarray(joint), np.asarray(b)-np.asarray(joint)
    denom = np.linalg.norm(u, axis=-1)*np.linalg.norm(v, axis=-1)
    cos = np.sum(u*v, axis=-1)/np.where(denom > 1e-9, denom, np.nan)
    return np.rad2deg(np.arccos(np.clip(cos, -1, 1)))


def smoothed(values, window=11):
    """Short rolling median; never interpolates across long occlusions."""
    import pandas as pd
    values = np.asarray(values, dtype=float)
    if values.ndim == 1:
        return pd.Series(values).rolling(window, center=True, min_periods=1).median().to_numpy()
    return np.column_stack([smoothed(values[:, i], window) for i in range(values.shape[1])])


def knee_flexion(hip, knee, ankle):
    return 180-angle_at_joint(hip, knee, ankle)


def finite_percentile(values, p=95):
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    return float(np.percentile(values, p)) if len(values) else float('nan')
