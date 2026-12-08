"""Exploratory raw-data features, NOT a recreation of original scoring.

Assumes the named Motive bone positions approximate lower-limb joint centers;
this assumption requires validation before clinical interpretation.
"""
import argparse
import numpy as np
from sports_motion.motive import MotiveRecording
from sports_motion.geometry import knee_flexion, smoothed, finite_percentile


def main():
    p=argparse.ArgumentParser()
    p.add_argument('file')
    p.add_argument('subject')
    p.add_argument('--raised',choices=['L','R'],help='For ASLR, moving side')
    a=p.parse_args()
    r=MotiveRecording(a.file,a.subject)
    print('Trial:',r.summary())
    for side in ('L','R'):
        hip=smoothed(r.get(f'{side}Thigh'))
        knee=smoothed(r.get(f'{side}Shin'))
        ankle=smoothed(r.get(f'{side}Foot'))
        flex=knee_flexion(hip,knee,ankle)
        print(f'{side} knee-flexion skeletal proxy p95: {finite_percentile(flex):.2f} degrees')
    if a.raised:
        foot=r.get(f'{a.raised}Foot')
        print(f'{a.raised} foot height excursion: '
              f'{np.nanmax(foot[:,1])-np.nanmin(foot[:,1]):.1f} mm')
    print('WARNING: Motive bone segment endpoints are not verified anatomical joint centers.')

if __name__=='__main__': main()
