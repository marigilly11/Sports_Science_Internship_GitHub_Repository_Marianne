"""Transparent *proxy* score rules, not an implementation of clinical FMS.

The saved first-analysis table uses these two engineering conventions.
Original instructor scores are **never** passed into the prediction functions.
"""
import math


def aslr_landmark_proxy(ratio):
    """0=hip proxy, .5=resting thigh midpoint, 1=knee joint line.

    NOTE: ASIS cannot be directly recovered from a generic Motive hip bone.
    Neutral-position, straight-knee and pain requirements are separately unknown.
    """
    if ratio is None or not math.isfinite(float(ratio)):
        return None
    return 3 if ratio < 0.5 else (2 if ratio <= 1.0 else 1)


def modified_squat_depth_proxy(included_knee_angle):
    """90 degrees is a *research heuristic*, NOT the official squat criterion."""
    if included_knee_angle is None or not math.isfinite(float(included_knee_angle)):
        return None
    return 2 if included_knee_angle <= 90 else 1


def pushup_proxy():
    """Kinematic traces cannot establish hand placement, pain or full criteria."""
    return None
