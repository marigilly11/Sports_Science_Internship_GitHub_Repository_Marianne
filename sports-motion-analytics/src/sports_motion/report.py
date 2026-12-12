"""Reconstruct the 2026 exploratory score comparison from saved measurements.

This is an exact **saved-feature replay**, not a raw OptiTrack reanalysis.
"""
from pathlib import Path
import argparse
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .scoring import aslr_landmark_proxy, modified_squat_depth_proxy, pushup_proxy


def run(source: Path, out: Path) -> pd.DataFrame:
    out.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(source)
    predictions = []
    for _, row in data.iterrows():
        if row.assessment == 'Active straight-leg raise':
            prediction = aslr_landmark_proxy(row.projection_ratio)
        elif row.assessment == 'Deep squat':
            prediction = modified_squat_depth_proxy(row.minimum_knee_angle_proxy_deg)
        else:
            prediction = pushup_proxy()
        predictions.append(prediction)
    data['replayed_score'] = pd.Series(predictions, dtype='Int64')
    data['comparison'] = data.apply(lambda r: 'Not scored' if pd.isna(r.replayed_score)
                          else ('Match' if r.replayed_score == r.professor_score else 'Mismatch'), axis=1)
    data.to_csv(out/'score_comparison.csv', index=False)
    report = data.dropna(subset=['replayed_score']).copy()
    n = len(report)
    matches = int((report.replayed_score == report.professor_score).sum())
    (out/'summary.txt').write_text(f'{matches}/{n} provisional predictions match. '
                                   'Two modified push-ups remain unscored.\n'
                                   'Scores are not externally validated.\n')
    fig, ax = plt.subplots(figsize=(10, 4.8))
    names = [f'{r.subject} | {r.assessment.replace("Active straight-leg raise", "ASLR").replace("Deep squat", "Squat").replace("Trunk stability push-up", "Push-up")} {r.side if r.side != "Final" else ""}' for _, r in data.iterrows()]
    xs = list(range(len(data)))
    ax.bar([x-.18 for x in xs], data.professor_score, width=.36, label='Professor')
    ax.bar([x+.18 for x in xs], data.replayed_score.astype('float64'), width=.36, label='Kinematic proxy')
    ax.set_xticks(xs, names, rotation=35, ha='right', fontsize=8)
    ax.set_ylim(0, 3.4)
    ax.set_ylabel('FMS scale (proxy vs instructor reference)')
    ax.legend()
    ax.set_title('Original exploratory comparison (saved-feature replay)')
    fig.tight_layout()
    fig.savefig(out/'score_comparison.png', dpi=175)
    plt.close(fig)
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, default=Path('data/reference/fms_first_analysis.csv'))
    parser.add_argument('--output', type=Path, default=Path('outputs/replayed'))
    args = parser.parse_args()
    results = run(args.source, args.output)
    print(results[['subject','assessment','side','professor_score','replayed_score','comparison']].to_string(index=False))

if __name__ == '__main__':
    main()
