"""Plot the previously saved bilateral ASLR measurements and review flags."""
from pathlib import Path
import argparse
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def run(source, dest):
    data = pd.read_csv(source).sort_values(['subject','side','rep'])
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    names = [f'{r.subject} {r.side.title()} #{r.rep}' for r in data.itertuples()]
    fig, axes = plt.subplots(2, 1, figsize=(11, 8), layout='constrained')
    for ax, column, threshold, title, unit in [
        (axes[0], 'stationary_knee_change_deg_p95', 5, 'Stationary knee flexion change', 'degrees'),
        (axes[1], 'stationary_knee_vertical_mm_p95', 20, 'Stationary knee vertical displacement', 'mm')]:
        values = data[column].to_numpy()
        ax.bar(range(len(data)), values)
        ax.axhline(threshold, color='black', ls='--', label=f'Exploratory tolerance: {threshold:g} {unit}')
        ax.set_xticks(range(len(data)), names, rotation=30, ha='right', fontsize=8)
        ax.set_ylabel(unit)
        ax.set_title(title)
        ax.legend()
    fig.suptitle('Bilateral ASLR compensation: saved measurements, not validated grades')
    fig.savefig(dest/'aslr_compensation.png', dpi=175)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', default='data/reference/aslr_bilateral_features.csv')
    parser.add_argument('--output', default='outputs/replayed')
    args = parser.parse_args()
    run(args.source, args.output)

if __name__ == '__main__':
    main()
