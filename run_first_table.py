"""Reconstruct November's first published FMS comparison FROM ITS SAVED FEATURES.

No CTW, no raw OptiTrack reanalysis. This script deliberately applies the
previously documented engineering scoring rules to archived measurements.
This is a transparent replay, not independent confirmation of FMS validity.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'first_analysis_saved_measurements.csv'
OUT = ROOT / 'results'


def score_aslr(ratio):
    """Approximate ankle projection bands: <0.5 =>3, <=1 =>2, >1 =>1.
    This uses a hip proxy for ASIS and ignores neutrality/pain; NOT official FMS.
    Accepts a saved projection ratio and returns a provisional grade, or None
    when the ratio is missing.
    """
    if pd.isna(ratio): return None
    return 3 if ratio < 0.5 else (2 if ratio <= 1 else 1)


def score_modified_squat(knee_angle):
    """Exploratory 90-degree included knee angle cutoff; NOT an FMS rule."""
    if pd.isna(knee_angle): return None
    return 2 if knee_angle <= 90 else 1


def evaluate(row):
    """Apply this historical replay's proxy rule to one saved-measurement row.

    Scores ASLR and modified-squat rows only; returns None for unsupported
    activities or conditions instead of fabricating a score.
    """
    if row['assessment'] == 'Active straight-leg raise':
        return score_aslr(row['projection_ratio'])
    if row['assessment'] == 'Deep squat' and row['condition'] == 'modified':
        return score_modified_squat(row['minimum_knee_angle_proxy_deg'])
    # Do not fabricate push-up scores when key FMS requirements are unobserved.
    return None


def main():
    """Replay saved feature measurements, compare labels, and save a CSV."""
    OUT.mkdir(exist_ok=True)
    df = pd.read_csv(SOURCE)
    df['recomputed_proxy_score'] = df.apply(evaluate, axis=1)
    def compare(r):
        """Label one row as MATCH, MISMATCH, or NOT SCORED."""
        p = r['recomputed_proxy_score']
        if pd.isna(p): return 'NOT SCORED'
        return 'MATCH' if int(p) == int(r['professor_score']) else 'MISMATCH'
    df['recomputed_comparison'] = df.apply(compare, axis=1)
    df.to_csv(OUT / 'reconstructed_first_table.csv', index=False)
    cols = ['subject','assessment','side','condition','professor_score',
            'recomputed_proxy_score','recomputed_comparison']
    print('\nRECONSTRUCTED FIRST FMS COMPARISON (provisional proxies, not official scores)')
    print(df[cols].to_string(index=False))
    n = int(df['recomputed_proxy_score'].notna().sum())
    m = int((df['recomputed_comparison'] == 'MATCH').sum())
    print(f'\n{m}/{n} provisional predictions match. {len(df)-n} not scored.')
    print(f'Saved: {OUT / "reconstructed_first_table.csv"}')
    print('NOTE: This replays SAVED numeric features; it does not re-extract raw OptiTrack trajectories.')


if __name__ == '__main__': main()
