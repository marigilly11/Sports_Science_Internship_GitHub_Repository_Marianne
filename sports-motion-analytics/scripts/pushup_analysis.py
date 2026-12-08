"""Explore a trunk-stability push-up recording without assigning an FMS grade.

Example: python scripts/pushup_analysis.py data/raw/trial.csv Marianne

These are movement diagnostics, not official clinical criteria. In particular,
hand placement, clearing pain and successful repetition cannot be established
from shoulder and waist trajectories alone.
"""
import argparse
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
from sports_motion.motive import MotiveRecording
from sports_motion.geometry import smoothed, finite_percentile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('file')
    parser.add_argument('subject')
    parser.add_argument('--out', default='outputs/pushup_diagnostic.png')
    args = parser.parse_args()
    rec = MotiveRecording(args.file,args.subject)
    shoulder = smoothed(rec.center('LShoulder', 'RShoulder'))
    pelvis = smoothed(rec.center('WaistLFront','WaistLBack','WaistRFront','WaistRBack'))
    t = rec.time
    if not np.isfinite(shoulder[:,1]).any() or not np.isfinite(pelvis[:,1]).any():
        raise RuntimeError('Insufficient valid shoulder/pelvis tracking for this trial.')
    sy,py = shoulder[:,1], pelvis[:,1]
    rel = sy-py
    horizontal = np.linalg.norm((shoulder-pelvis)[:,[0,2]],axis=1)
    angle = np.rad2deg(np.arctan2(rel,horizontal))
    peaks,_=find_peaks(sy, distance=max(1,int(.65*rec.fps)),prominence=35)
    climbs=[]
    for p in peaks:
        a=max(0,p-int(2.5*rec.fps))
        if not np.isfinite(sy[a:p]).any():
            continue
        start=int(a+np.nanargmin(sy[a:p]))
        if sy[p]-sy[start] >= 65 and t[p]-t[start]>=.18:
            climbs.append((start,int(p)))
    fig,axs=plt.subplots(3,1,figsize=(10,8),sharex=True,layout='constrained')
    axs[0].plot(t,sy,label='Shoulder Y')
    axs[0].plot(t,py,label='Pelvis Y')
    axs[0].set_ylabel('Y (mm)'); axs[0].legend()
    axs[1].plot(t,rel); axs[1].set_ylabel('Shoulder - pelvis Y (mm)')
    axs[2].plot(t,angle); axs[2].set_ylabel('Trunk inclination proxy (deg)')
    axs[2].set_xlabel('Seconds')
    for i,(a,b) in enumerate(climbs,1):
        for ax in axs: ax.axvspan(t[a],t[b],alpha=.16,color='#3D80AD')
        relative_change=finite_percentile(abs(rel[a:b+1]-rel[a]),95)
        print(f'Candidate {i}: {t[a]:.2f}–{t[b]:.2f}s; '
              f'shoulder rise={sy[b]-sy[a]:.1f}mm; '
              f'95th relative-height change={relative_change:.1f}mm')
    axs[0].set_title('Exploratory push-up diagnostics; no automatic FMS grade')
    dest=Path(args.out); dest.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(dest,dpi=170)
    plt.close(fig)
    print(f'Created {dest}; hand position and pain not verified.')

if __name__=='__main__': main()
