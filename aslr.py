"""Active Straight-Leg Raise (ASLR): independent ankle landmark proxy and bilateral compensation checks.
"""
import numpy as np
from fms_common import load_motive, smooth, angle, choose_peaks, waist, maxabs_change, result_plot

# Manually verified criterion observations for subjects Marianne and Elizabeth.
MANUAL_STATIONARY_LEG_NEUTRALITY = {('Marianne', 'left'): False}

#Cap a landmark proxy at 1 when manual review confirms a non neutral leg. Neutral observations leave the landmark proxy unchanged. Provisional adjustment.
def adjust_for_stationary_leg(landmark_proxy_score, stationary_leg_neutral):
    if stationary_leg_neutral is False:
        return 1
    return landmark_proxy_score


def evaluate(path, subject, side, plots_dir, stationary_leg_neutral=None):
    """Extract ASLR repetitions, proxy scores, compensation measures, and a plot.

    'path' is a Motive CSV; 'subject' selects its marker namespace; 'side'
    identifies the moving leg; 'plots_dir' receives a diagnostic plot. Pass
    'stationary_leg_neutral' only when the opposite leg has been manually
    reviewed as True or False. Returns one feature dictionary per detected rep.
    """
    vec,t,rate=load_motive(path,subject)
    moving='R' if side.lower().startswith('r') else 'L'
    still='L' if moving=='R' else 'R'
    hip=smooth(waist(vec))
    ankle=smooth(vec(moving+'AnkleOut'))
    knee=smooth(vec(moving+'KneeOut'))
    other_ankle=smooth(vec(still+'AnkleOut'))
    other_knee=smooth(vec(still+'KneeOut'))
    moving_thigh=smooth(vec(moving+'Thigh'))
    still_thigh=smooth(vec(still+'Thigh'))
    # Vertical in Motive's export is Y. Position landmarks are approximations.
    leg=np.linalg.norm((ankle-hip)[:,[0,2]],axis=1)
    height=ankle[:,1]-hip[:,1]
    elev=np.degrees(np.arctan2(height, np.maximum(leg,1)))
    knee_flex=180-angle(moving_thigh,knee,ankle)
    still_knee_flex=180-angle(still_thigh,other_knee,other_ankle)
    still_hip_flex=180-angle(hip,still_thigh,other_knee)
    pelvic_tilt=np.degrees(np.arctan2(vec('WaistRFront')[:,1]-vec('WaistLFront')[:,1],
                    np.linalg.norm((vec('WaistRFront')-vec('WaistLFront'))[:,[0,2]],axis=1)+1e-9))
    pelvic_tilt=smooth(pelvic_tilt)
    prominence=max(10, float(np.nanpercentile(elev,90)-np.nanpercentile(elev,10))*.25)
    peaks=choose_peaks(elev,rate,prominence,.65)
    # Use peaks associated with genuine leg elevation, not setup motion.
    peaks=peaks[elev[peaks] > max(20,float(np.nanpercentile(elev,40))+10)]
    if len(peaks)>4:peaks=sorted(peaks,key=lambda i:elev[i],reverse=True)[:4];peaks=np.sort(peaks)
    rows=[]
    for rep,p in enumerate(peaks,1):
        lo=max(0,p-int(.4*rate));hi=min(len(t)-1,p+int(.2*rate))
        base_idx=np.arange(max(0,p-int(.8*rate)),max(1,p-int(.5*rate)))
        if len(base_idx)<2:base_idx=np.arange(0,max(1,lo))
        baseline=lambda z:float(np.nanmedian(z[base_idx]))
        idx=np.arange(lo,hi+1)
        # Projection of moving ankle onto horizontal resting thigh axis.
        # Hip reference approximates ASIS, knee approximates knee joint line.
        h=hip[p,[0,2]];k=other_knee[p,[0,2]];a=ankle[p,[0,2]]
        axis=k-h
        ratio=float(np.dot(a-h,axis)/(np.dot(axis,axis)+1e-9))
        band=3 if ratio<.5 else (2 if ratio<=1 else 1)
        knee_delta=maxabs_change(still_knee_flex,baseline(still_knee_flex),idx)
        hip_delta=maxabs_change(still_hip_flex,baseline(still_hip_flex),idx)
        knee_vertical=maxabs_change(other_knee[:,1],baseline(other_knee[:,1]),idx)
        ankle_vertical=maxabs_change(other_ankle[:,1],baseline(other_ankle[:,1]),idx)
        pelvis_delta=maxabs_change(pelvic_tilt,baseline(pelvic_tilt),idx)
        adjusted_score=adjust_for_stationary_leg(band,stationary_leg_neutral)
        neutrality=(
            'NEUTRAL' if stationary_leg_neutral is True else
            'NOT NEUTRAL' if stationary_leg_neutral is False else
            'UNVERIFIED'
        )
        flags=[]
        if knee_delta>5:flags.append('stationary_knee_change_gt_5deg')
        if hip_delta>5:flags.append('stationary_hip_change_gt_5deg')
        if knee_vertical>20:flags.append('stationary_knee_move_gt_20mm')
        if ankle_vertical>20:flags.append('stationary_ankle_move_gt_20mm')
        if pelvis_delta>5:flags.append('pelvis_tilt_change_gt_5deg')
        rows.append(dict(subject=subject,activity='ASLR',condition='standard',side=side,repetition=rep,
             peak_time_s=float(t[p]),peak_elevation_deg=float(elev[p]),projection_ratio=ratio,
             landmark_proxy_score=band,neutrality_adjusted_proxy_score=adjusted_score,
             stationary_leg_neutrality=neutrality,
             moving_knee_flex_deg=float(knee_flex[p]),
             stationary_knee_flex_deg_at_baseline=baseline(still_knee_flex),
             stationary_knee_flex_deg_at_peak=float(still_knee_flex[p]),
             stationary_knee_change_deg=knee_delta,stationary_hip_change_deg=hip_delta,
             stationary_knee_vertical_mm=knee_vertical,stationary_ankle_vertical_mm=ankle_vertical,
             pelvic_tilt_change_deg=pelvis_delta,compensation_flags=';'.join(flags),
             stationary_leg_review=(
                 'MANUALLY VERIFIED NON-NEUTRAL: proxy capped at 1'
                 if stationary_leg_neutral is False else
                 'MANUALLY VERIFIED NEUTRAL'
                 if stationary_leg_neutral is True else
                 'MANUAL REVIEW REQUIRED: verify nonmoving leg remained neutral'
             ),
             official_score='',
             status=(
                 'KINEMATIC_PROXY_ONLY: non-neutral stationary leg; score capped at 1; pain unassessed'
                 if stationary_leg_neutral is False else
                 'KINEMATIC_PROXY_ONLY: stationary leg manually verified neutral; pain unassessed'
                 if stationary_leg_neutral is True else
                 'KINEMATIC_PROXY_ONLY: ASIS/neutrality/pain require verification'
             )))
    result_plot(t,[('Raised elevation (deg)',elev),('Raised knee flex (deg)',knee_flex),
        ('Stationary knee flex (deg)',still_knee_flex),('Stationary knee Y (mm)',other_knee[:,1]),
        ('Stationary ankle Y (mm)',other_ankle[:,1]),('Pelvic frontal tilt (deg)',pelvic_tilt)],
        subject+' '+side+' ASLR',str(plots_dir/f'{subject.lower()}_aslr_{side.lower()}.png'))
    return rows
