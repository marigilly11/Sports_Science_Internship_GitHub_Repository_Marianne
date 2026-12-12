"""Deep squat (standard and modified): geometric screening proxies"""
import numpy as np
from fms_common import load_motive, smooth, angle, waist, result_plot

def evaluate(path,subject,condition,plots_dir):
    """Measure squat geometry and return one provisional feature record.

    'path' is a Motive CSV for 'subject'; 'condition' identifies standard or
    modified performance, and 'plots_dir' receives a diagnostic figure. The
    modified condition gets the exploratory 90-degree knee-angle proxy.
    """
    vec,t,rate=load_motive(path,subject)
    hip=smooth(waist(vec)); chest=smooth(vec('Chest'))
    knee_angles=[]; thigh_angles=[]; heel_motion=[]; knee_tracking=[]
    for s in 'LR':
        thigh=smooth(vec(s+'Thigh'));knee=smooth(vec(s+'KneeOut'))
        ank=smooth(vec(s+'AnkleOut'));heel=smooth(vec(s+'Heel'));toe=smooth(vec(s+'Toe'))
        ka=angle(thigh,knee,ank)
        knee_angles.append(ka)
        v=hip-knee
        thigh_angles.append(np.degrees(np.arctan2(v[:,1],np.linalg.norm(v[:,[0,2]],axis=1)+1e-9)))
        heel_motion.append(heel[:,1]-np.nanmedian(heel[:max(10,int(rate)),1]))
        knee_tracking.append(np.linalg.norm((knee-toe)[:,[0,2]],axis=1))
    knee_min=np.minimum(*knee_angles)
    femur_min=np.minimum(*thigh_angles)
    # A squat is a low hip relative to the resting hip height; isolate lower phase.
    hipY=hip[:,1];valid=hipY<np.nanpercentile(hipY,35)
    if valid.any():p=int(np.nanargmin(hipY))
    else:p=int(np.nanargmin(hipY))
    # This 90-degree proxy replicates our exploratory rule, NOT official FMS instructions.
    min_angle=float(knee_min[p]); depth_proxy=2 if min_angle<=90 else 1
    torso=chest-hip
    trunk_incl=np.degrees(np.arctan2(np.linalg.norm(torso[:,[0,2]],axis=1),np.abs(torso[:,1])+1e-9))
    rows=[dict(subject=subject,activity='Deep squat',condition=condition,side='bilateral',repetition=1,
        deepest_time_s=float(t[p]),minimum_knee_included_angle_deg=min_angle,
        femur_to_horizontal_proxy_deg=float(femur_min[p]),trunk_inclination_deg=float(trunk_incl[p]),
        heel_vertical_change_mm=float(np.nanmax([heel_motion[0][p],heel_motion[1][p]])),
        knee_to_toe_horizontal_distance_mm=float(np.nanmax([knee_tracking[0][p],knee_tracking[1][p]])),
        depth_proxy_score=depth_proxy if condition=='modified' else '',
        official_score='',status='KINEMATIC_PROXY_ONLY: squat heel support, dowel, knee-over-foot and pain unverified')]
    result_plot(t,[('Hip height Y (mm)',hipY),('Left knee included angle',knee_angles[0]),
           ('Right knee included angle',knee_angles[1]),('Trunk inclination (deg)',trunk_incl)],
           subject+' '+condition+' deep squat',str(plots_dir/f'{subject.lower()}_squat_{condition}.png'))
    return rows
