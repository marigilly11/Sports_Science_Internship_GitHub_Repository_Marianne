"""Reader for OptiTrack Motive 1.23 multi-row-header CSV exports.

Only Position XYZ columns are used. Rotation quaternions and unlabeled markers
are ignored. All distances in the original files are in millimeters.
"""
from pathlib import Path
import csv
import numpy as np


class MotiveRecording:
    """Subject-specific position trajectories with their sample timestamps."""

    def __init__(self, file_path: str | Path, subject: str):
        file_path = Path(file_path)
        with file_path.open(newline='', encoding='utf-8-sig') as handle:
            reader = csv.reader(handle)
            metadata = next(reader)
            next(reader)  # blank line
            rows = [next(reader) for _ in range(5)]
            # rows: Type, Name, ID, Rotation/Position, X/Y/Z
            self.positions = {}
            columns = {}
            for column in range(2, len(rows[1])):
                name = rows[1][column]
                if not name.startswith(subject + ':') or rows[3][column] != 'Position':
                    continue
                axis = rows[4][column]
                if axis not in {'X','Y','Z'}:
                    continue
                label = name.split(':', 1)[1]
                columns.setdefault(label, {})[axis] = column
            used = {'Frame': 0, 'Time': 1}
            for label, axes in columns.items():
                if set(axes) == {'X','Y','Z'}:
                    for axis in 'XYZ':
                        used[f'{label}.{axis}'] = axes[axis]
            numeric = {key: [] for key in used}
            for row in reader:
                if not row or not row[0].strip():
                    continue
                for name, idx in used.items():
                    try:
                        numeric[name].append(float(row[idx]))
                    except (ValueError, IndexError):
                        numeric[name].append(np.nan)
        self.time = np.array(numeric['Time'], dtype=float)
        meta = dict(zip(metadata[::2], metadata[1::2]))
        if self.time.size < 3:
            raise ValueError(f'No time series found in {file_path}')
        # Motive timestamps can be rounded (e.g. 0.008 seconds), which would
        # misleadingly suggest 125 Hz for a 120 Hz recording. Prefer metadata.
        self.fps = float(meta.get('Export Frame Rate') or meta.get('Capture Frame Rate')
                         or 1 / np.nanmedian(np.diff(self.time)))
        self.labels = sorted(columns)
        for label in columns:
            if all(f'{label}.{a}' in numeric for a in 'XYZ'):
                self.positions[label] = np.column_stack([numeric[f'{label}.{a}'] for a in 'XYZ'])

    def get(self, name: str) -> np.ndarray:
        """Return 3D array; missing markers become NaN instead of guessed values."""
        return self.positions.get(name, np.full((len(self.time), 3), np.nan))

    def center(self, *names: str) -> np.ndarray:
        """Mean of available landmarks; all-NaN frames stay missing."""
        with np.errstate(invalid='ignore'):
            return np.nanmean(np.stack([self.get(n) for n in names]), axis=0)

    def summary(self) -> dict:
        return {'frames': len(self.time), 'fps_estimate': round(self.fps, 3),
                'duration_s': round(float(self.time[-1]-self.time[0]), 3),
                'available_position_markers': len(self.positions)}
