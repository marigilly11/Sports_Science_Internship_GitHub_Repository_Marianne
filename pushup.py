"""Trunk stability push-up kinematic proxy"""
import numpy as np
from scipy.signal import find_peaks
from fms_common import angle, load_motive, smooth, waist, result_plot


MIN_STARTUP_S = 0.5
MIN_RISE_PROMINENCE_MM = 60.0
MIN_REP_EXCURSION_MM = 80.0
MIN_HIP_EXCURSION_MM = 40.0
MIN_ELBOW_EXTENSION_DEG = 160.0

#Detect chest-rise peaks after excluding startup motion and small rises.
def _rise_peaks(signal, rate):
    start = min(len(signal) - 1, int(MIN_STARTUP_S * rate))
    peaks, _ = find_peaks(
        signal[start:],
        prominence=MIN_RISE_PROMINENCE_MM,
        distance=max(1, int(0.8 * rate)),
    )
    return peaks + start


def _proxy_score(
    chest_rise, hip_rise, correlation, trunk_angle_range, completed,
    elbow_extension,
):
    """Assign a provisional repetition grade from rise, coordination, and elbows.

    Returns '(score, reason)'. A failed/incomplete lift or insufficient bilateral
    elbow extension receives 1; a coordinated controlled lift  with no lag in the spine receives 3; other
    detected successful lifts receive 2. Thresholds are experimental proxies.
    """
    if (
        not completed
        or not np.isfinite(chest_rise)
        or not np.isfinite(hip_rise)
        or not np.isfinite(correlation)
        or not np.isfinite(trunk_angle_range)
        or not np.isfinite(elbow_extension)
        or chest_rise < MIN_REP_EXCURSION_MM
        or hip_rise < MIN_HIP_EXCURSION_MM
        or correlation < 0.5
    ):
        return 1, 'No complete, coordinated torso lift detected'
    if elbow_extension < MIN_ELBOW_EXTENSION_DEG:
        return 1, 'No full bilateral elbow extension detected'
    if correlation >= 0.8 and trunk_angle_range <= 12:
        return 3, 'Coordinated lift with limited trunk-angle change'
    return 2, 'Lift detected, but coordination or trunk control was limited'


def assessment_score(standard_score, modified_score):
    """Combine condition proxies using the standard-then-modified challenge order."""
    if standard_score is not None and standard_score >= 3:
        return 3
    if modified_score is not None and modified_score >= 2:
        return 2
    return 1


def evaluate(path, subject, condition, plots_dir):
    """Extract push-up rise features, provisional repetition scores, and a plot.

    Reads a Motive CSV for 'subject' and condition ('standard' or 'modified').
    Returns one dictionary per detected rise, or one explicit no-rise record.
    The proxy cannot verify hand placement, pain, or official FMS form.
    """
    vec, t, rate = load_motive(path, subject)
    shoulder = np.nanmean(
        np.stack([smooth(vec('LShoulder')), smooth(vec('RShoulder'))]), axis=0
    )
    raw_chest = vec('Chest')
    chest_coverage = float(np.mean(np.isfinite(raw_chest).all(axis=1)))
    chest = smooth(raw_chest)
    chest = np.where(np.isfinite(chest), chest, shoulder)
    waist_markers = np.stack([
        vec('WaistLFront'),
        vec('WaistRFront'),
        vec('WaistLBack'),
        vec('WaistRBack'),
    ])
    waist_coverage = float(
        np.mean(np.isfinite(waist_markers).all(axis=2).any(axis=0))
    )
    hip = smooth(waist(vec))
    ch = chest[:, 1]
    hy = hip[:, 1]
    sh = shoulder[:, 1]
    left_elbow_angle = angle(
        smooth(vec('LShoulder')),
        smooth(vec('LElbowOut')),
        smooth(vec('LWristOut')),
    )
    right_elbow_angle = angle(
        smooth(vec('RShoulder')),
        smooth(vec('RElbowOut')),
        smooth(vec('RWristOut')),
    )

    dt = np.nanmedian(np.diff(t))
    cv = np.gradient(ch, dt)
    hv = np.gradient(hy, dt)
    rise_peaks = _rise_peaks(ch, rate)
    start = min(len(t) - 1, int(MIN_STARTUP_S * rate))
    if not np.isfinite(ch[start:]).any() or not np.isfinite(hy[start:]).any():
        raise ValueError(f'No usable torso markers for {subject} {condition} push-up')

    body = np.linalg.norm((shoulder - hip)[:, [0, 2]], axis=1)
    trunk_incl = np.degrees(np.arctan2(sh - hy, body + 1e-9))
    relative_hip_height = hy - sh

    rows = []
    if len(rise_peaks):
        for repetition, peak in enumerate(rise_peaks, start=1):
            previous_peak = rise_peaks[repetition - 2] if repetition > 1 else start
            trough_start = max(previous_peak, peak - int(2 * rate))
            trough = trough_start + int(
                np.nanargmin(ch[trough_start:peak])
            )
            chest_rise = float(ch[peak] - ch[trough])

            next_peak = (
                rise_peaks[repetition]
                if repetition < len(rise_peaks)
                else len(ch)
            )
            post_end = min(next_peak, peak + max(1, int(3 * rate)))
            post_trough = peak + int(np.nanargmin(ch[peak:post_end]))
            completed = bool(
                ch[post_trough] <= ch[peak] - max(40.0, 0.5 * chest_rise)
            )

            hip_rise = float(hy[peak] - hy[trough])
            local_ch = ch[trough:peak + 1]
            local_hy = hy[trough:peak + 1]
            corr = (
                float(np.corrcoef(local_ch, local_hy)[0, 1])
                if len(local_ch) > 4
                and np.std(local_ch) > 1e-9
                and np.std(local_hy) > 1e-9
                else np.nan
            )
            angle_range = float(
                np.nanmax(trunk_incl[trough:peak + 1])
                - np.nanmin(trunk_incl[trough:peak + 1])
            )
            left_extension = float(
                np.nanmax(left_elbow_angle[trough:peak + 1])
            )
            right_extension = float(
                np.nanmax(right_elbow_angle[trough:peak + 1])
            )
            bilateral_extension = min(left_extension, right_extension)
            score, reason = _proxy_score(
                chest_rise, hip_rise, corr, angle_range, completed,
                bilateral_extension,
            )
            rise_idx = trough + int(np.nanargmax(cv[trough:peak + 1]))
            rows.append(dict(
                subject=subject,
                activity='Trunk stability push-up',
                condition=condition,
                side='bilateral',
                repetition=repetition,
                rise_detected=True,
                candidate_rise_time_s=float(t[rise_idx]),
                chest_hip_correlation=corr,
                local_chest_hip_correlation=corr,
                peak_chest_velocity_mm_s=float(cv[rise_idx]),
                chest_rise_mm=chest_rise,
                hip_rise_mm=hip_rise,
                hip_velocity_at_peak_mm_s=float(hv[rise_idx]),
                shoulder_to_hip_relative_height_change_mm=float(
                    np.nanmax(relative_hip_height[trough:peak + 1])
                    - np.nanmin(relative_hip_height[trough:peak + 1])
                ),
                trunk_angle_range_deg=angle_range,
                left_elbow_extension_deg=left_extension,
                right_elbow_extension_deg=right_extension,
                bilateral_elbow_extension_deg=bilateral_extension,
                chest_marker_coverage=chest_coverage,
                waist_marker_coverage=waist_coverage,
                kinematic_proxy_score=score,
                official_score='',
                score_reason=reason,
                status='; '.join([
                    'KINEMATIC PROXY ONLY',
                    *(
                        ['chest marker sparse/missing; shoulder fallback/interpolation used']
                        if chest_coverage < 0.8 else []
                    ),
                    *(
                        ['waist markers sparse; Ab fallback used']
                        if waist_coverage < 0.8 else []
                    ),
                    'chin/clavicle level inferred from condition; alignment not checked',
                    f'bilateral elbow extension must reach '
                    f'{MIN_ELBOW_EXTENSION_DEG:.0f} degrees',
                    'pain unverified',
                ]),
            ))
    else:
        score, reason = _proxy_score(
            0.0, 0.0, np.nan, np.nan, False, np.nan
        )
        rows.append(dict(
            subject=subject,
            activity='Trunk stability push-up',
            condition=condition,
            side='bilateral',
            repetition=1,
            rise_detected=False,
            candidate_rise_time_s=np.nan,
            chest_hip_correlation=np.nan,
            local_chest_hip_correlation=np.nan,
            peak_chest_velocity_mm_s=np.nan,
            chest_rise_mm=0.0,
            hip_rise_mm=0.0,
            hip_velocity_at_peak_mm_s=np.nan,
            shoulder_to_hip_relative_height_change_mm=np.nan,
            trunk_angle_range_deg=np.nan,
            left_elbow_extension_deg=np.nan,
            right_elbow_extension_deg=np.nan,
            bilateral_elbow_extension_deg=np.nan,
            chest_marker_coverage=chest_coverage,
            waist_marker_coverage=waist_coverage,
            kinematic_proxy_score=score,
            official_score='',
            score_reason=reason,
            status='KINEMATIC PROXY ONLY; no clear rise detected; pain unverified',
        ))

    chest_label = (
        'Chest Y (mm)' if chest_coverage >= 0.8
        else 'Chest/shoulder proxy Y (mm)'
    )
    result_plot(
        t,
        [(chest_label, ch), ('Hip Y (mm)', hy), ('Torso Y velocity (mm/s)', cv),
         ('Shoulder-hip height (mm)', sh - hy)],
        subject + ' ' + condition + ' push-up',
        str(plots_dir / f'{subject.lower()}_pushup_{condition}.png'),
    )
    return rows
