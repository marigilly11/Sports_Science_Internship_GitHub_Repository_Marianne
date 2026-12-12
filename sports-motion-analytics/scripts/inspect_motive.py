"""Describe a single Motive trial without sharing its participant trajectories."""
import argparse
from sports_motion.motive import MotiveRecording

parser=argparse.ArgumentParser()
parser.add_argument('csv_file')
parser.add_argument('subject',help='Must match Motive Name header prefix')
args=parser.parse_args()
recording=MotiveRecording(args.csv_file,args.subject)
print(recording.summary())
print('First markers:',', '.join(recording.positions.keys())[:400])
