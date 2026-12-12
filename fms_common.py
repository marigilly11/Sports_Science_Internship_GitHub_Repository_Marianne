"""Motive CSV loader and kinematics helpers. Positions are exported in millimeters."""
import csv
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter, find_peaks


def load_motive(path, subject):
    """Load a subject's XYZ marker positions and time values from a Motive CSV.

    Returns `(vec, time, rate)`: `vec(name)` provides an N-by-3 millimeter
    array, time is in seconds, and rate is the estimated sample frequency.
    Missing marker coordinates raise ValueError rather than returning partial
    vectors.
    """
    with open(path, newline='', encoding='utf-8-sig') as f:
        r = csv.reader(f)
        meta = next(r)
        next(r); types = next(r); names = next(r); next(r)
        quantities = next(r); axes = next(r)
    columns = {('Frame','') : 0, ('Time',''):1}
    prefix = subject + ':'
    for i in range(2, len(axes)):
        if (i < len(names) and names[i].startswith(prefix) and quantities[i] == 'Position'
                and axes[i] in ('X','Y','Z')):
            name = names[i].split(':',1)[1]
            columns[(name,axes[i])] = i
    usecols = sorted(set(columns.values()))
    frame = pd.read_csv(path, skiprows=7, header=None, usecols=usecols, low_memory=False)
    frame = frame.apply(pd.to_numeric, errors='coerce')
    def vec(name):
        """Return the requested marker's XYZ coordinates or raise if absent."""
        indices = [columns.get((name,axis)) for axis in 'XYZ']
        if any(x is None for x in indices):
            raise ValueError(f'Cannot find 3D position for {subject}:{name} in {path}')
        return frame[indices].to_numpy(dtype=float)
    time = frame[1].to_numpy(dtype=float)
    dt = np.nanmedian(np.diff(time))
    rate = 1 / dt if np.isfinite(dt) and dt>0 else 120
    return vec, time, rate


def smooth(v, n=15):
    """Interpolate missing samples and smooth a 1D signal or each 2D column."""
    a=np.asarray(v,dtype=float)
    if a.ndim==2:
        return np.column_stack([smooth(a[:,j],n) for j in range(a.shape[1])])
    b=pd.Series(a).interpolate(limit_direction='both').to_numpy()
    if np.count_nonzero(np.isfinite(b))<3:return b
    w=min(n, len(b) if len(b)%2 else len(b)-1)
    return savgol_filter(b, w, 2) if w>=5 else b


def angle(a,b,c):
    """Return point angle ABC in degrees for corresponding 3D sample arrays."""
    u=a-b; v=c-b
    numerator=np.sum(u*v,axis=1)
    denominator=np.linalg.norm(u,axis=1)*np.linalg.norm(v,axis=1)
    return np.rad2deg(np.arccos(np.clip(numerator/np.maximum(denominator,1e-9),-1,1)))


def choose_peaks(signal, rate, prominence, min_distance_s=0.6):
    """Find peaks after light smoothing, respecting prominence and spacing."""
    sm=smooth(signal, max(7, int(rate*.11)//2*2+1))
    good=np.isfinite(sm)
    if not good.any():return np.array([],dtype=int)
    return find_peaks(sm,prominence=prominence,distance=max(1,int(min_distance_s*rate)))[0]


def waist(vec):
    """Estimate the waist center from four markers, falling back to the Ab marker."""
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)
        p=np.nanmean(np.stack([vec('WaistLFront'),vec('WaistRFront'),vec('WaistLBack'),vec('WaistRBack')]),axis=0)
    fallback=vec('Ab')
    return np.where(np.isfinite(p),p,fallback)


def maxabs_change(x, baseline, idx):
    """Summarize absolute deviation from baseline using the 95th percentile."""
    return float(np.nanpercentile(np.abs(x[idx]-baseline),95))


def result_plot(t, curves, title, out):
    """Save stacked time-series diagnostic plots for the supplied signals."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axs=plt.subplots(len(curves),1,figsize=(11,2.6*len(curves)),sharex=True,layout='constrained')
    if len(curves)==1: axs=[axs]
    for ax,(label,signal) in zip(axs,curves):
        ax.plot(t,signal,lw=1.4);ax.set_ylabel(label); ax.grid(alpha=.2)
    axs[0].set_title(title);axs[-1].set_xlabel('Time (s)')
    fig.savefig(out,dpi=155);plt.close(fig)
