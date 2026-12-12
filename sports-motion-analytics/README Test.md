# Sports Science Internship - Sports Analytics - OptiTrack First Analysis

**Sports science internship - Fall 2026**  
**Status:** research project FMS / The project continues on; **not** a clinical FMS scoring application.

This repository documents the practical work completed during the Fall 2026 Sports Science Internship in the motion capture laboratory, including hands-on activities and research projects related to sports analytics.

**September 15 - September 22**  
For the first analyzed movement recordings at the lab, we practiced being the subjects by doing different sports movements. My colleague did a golf movement, and I did the left-hand tennis technique. Each one of us did three repetitions of each movement and it lasted each for 15 seconds.

<img src="figures/Image_left_tennis_movement.png" width="30%" alt="Description">

For the analysis of this activity, we were able to segment out the different trials/repetitions for each activity. In my case, I reviewed the frame ranges for each peak and analyzed the movement patterns of the left and right arms during the two-handed backhand, using the data I collected alongside the video footage. I also plan to calculate the right hand's velocity along the x, y, and z axes (in units per second) for each frame and generate a graph with the help of Excel.

<img src="figures/Picture1_Right_hand_Graph.png" width="50%" alt="Description">

The previous graph shows a pattern of low speed, followed by a peak, another period of low speed, a second peak, and then a return to low speed. The analysis was based on the assumption that each peak represents the point of maximum velocity reached while raising the elbow to head height, which corresponds to the final phase of the left-hand movement during a two-handed tennis stroke.

The first trial started around frame 1045 and reached a peak at frame 1284. The second trial started around frame 1486 and peaked at frame 1593, while the third trial starting at frame 1780 and peaked at frame 1884.

Comparison graph obtained with the help of Chatgpt:

<img src="figures/Rhand_graph_AI_to_compare.png" width="50%" alt="Description">

The second point to focus on in this activity was to isolate 1-2 angles or positions from the raw data that are important to our activity. In this case, right and left elbow flexion angles were selected for each trial. To calculate these angles, data from the right upper arm, right forearm, and right hand were used to determine the elbow angle frame by frame.

1. Right and left elbow flexion/extension:
<img src="figures/Elbow FlexionExtension Kinematics - Trial 1.png" width="50%" alt="Description">
<img src="figures/Elbow FlexionExtension Kinematics - Trial 2.png" width="50%" alt="Description">
<img src="figures/Elbow FlexionExtension Kinematics - Trial 3.png" width="50%" alt="Description">

Now, comparing the motion curves from the machine to the videos we recorded at the lab doing the activities, it can be observed that in trials 2 and 3 the flexion-extension patterns between the right and left elbows were similar, mostly during the main phase of the movement. Trial 1 shows slightly greater elbow flexion in the left elbow than in the right during the preparation and midpoint phases of the movement. This difference is likely because it was the first trial of the procedure, and the subject needed time to adjust to the movement and become comfortable performing it. Overall, the movement patterns were consistent between both elbows across all trials, although small differences in joint angles and timing were observed during the preparation and baseline positions.

**September 29**
1. Considering data from the right forearm Tennis - Marianne, I obtained the following graph:
<img src="figures/tennis_velocity_Marianne.png" width="50%" alt="Description">

Steps explanation:
•	Using the right forehand data (RF arm in the positions x, y and z), the velocity was calculated for each position component to obtain one velocity in total.
•	My right-hand velocity signal shows six prominent movement peaks, rather than three. They occur at approximately 4.49, 7.63, 10.83, 14.11, 17.26, and 20.36 seconds.
•	I think that this time I did more movements than the three trials for the right-hand forehand movement.

2. Activity: Jumping Jacks 5 good, 5 bad – Velocity curve using the Right Hand data (Rhand):

•	First, we did the “good” movement of the jumping jacks and then the “incorrect” movements of the jumping jacks.
•	I didn't know how to say if the second time was incorrect compared to the first jumping jacks, but I was thinking of using the velocity to show how closely the movements the second time resemble the first jumping jack “correct” movements.
•	I used the columns of Time and positions X, Y and Z for the Right hand (Rhand skeletal segment) and left hand (LHand skeletal segment) from the CSV file. 
•	Can be organized as Time, Rhand Position x, Lhand Position x, Rhand Position y, Lhand Position y, Rhand Position z, Lhand Position z. 
•	And each velocity component (vx,vy,vz) is obtained by subtracting, for each frame, the positions immediately before and after the frame being analyzed. The velocity was then calculated for the right hand with the square root of the sum of all velocity components.

** This is the magnitude of the three-dimensional velocity vector, technically called resultant speed or resultant velocity. It provides one scalar measurement for each frame and is therefore suitable for one-dimensional Dynamic Time Warping (DTW). **


This repository documents an exploratory motion-capture analysis conducted with 
OptiTrack Motive CSV exports. Two subjects performed functional-movement screens
(ASLR, overhead deep squat, and trunk stability push-up; standard/modified
conditions where applicable). Earlier exploratory work also analyzed curls,
push-ups, and jumping jacks using multidimensional Canonical Time Warping (CTW)
and hybrid clustering.

> **Important:** The first FMS score comparison can be replayed exactly from
> derived, pseudonymized measurement tables. This does **not** mean the original
> raw-data signal-processing pipeline or CTW analysis has been independently
> reproduced. See [Reproducibility](docs/REPRODUCIBILITY.md).

## Results at a glance

| Assessment | Subject A — instructor / proxy | Subject B — instructor / proxy |
|---|---|---|
| ASLR right | 2 / 2 | 2 / 2 |
| ASLR left | 2 / 2 | **1 / 2 (mismatch)** |
| Modified overhead squat | 2 / 2 | 1 / 1 |
| Modified trunk stability push-up | 1 / unscored | 1 / unscored |

**Five of six scored proxy predictions agree.** Two push-up results are
abstentions; they must not be counted as matches or errors. These figures are
in-sample agreement on a tiny dataset, not validated accuracy estimates.

The original ASLR classification used a raised-ankle projection along the
stationary thigh, approximating the FMS landmarks, and does not fully apply
stationary-leg neutral, knee extension, pelvic compensation or pain criteria.
The revised bilateral analysis flagged compensation for Subject A's left-leg
raises but did not explain Subject B's lower instructor score.

![Reconstructed reference score comparison](figures/score_comparison.png)

![Bilateral ASLR compensation](figures/aslr_compensation.png)

## Repo contents

```text
src/sports_motion/
  motive.py       # Parse Motive multi-row CSV header + subject-specific XYZ
  geometry.py     # Joint-angle and smoothing helpers
  scoring.py      # Explicit *experimental* score-proxy functions
  report.py       # Reconstruct archived original score comparison
  plots.py        # Rebuild archived bilateral compensation figure
scripts/
  inspect_motive.py # Inspect local private raw CSV metadata
  pushup_analysis.py # Enhanced shoulder–pelvis motion diagnostics
  inspect_raw_demo.py # Simple ASLR/squat feature inspection demo
  optional_ctw.py   # Optional educational CCA + DTW alignment demo
  ...
data/reference/  # Pseudonymized archived derived features
figures/          # Reproducible visualizations
outputs/          # Generated locally, ignored by Git
raw_data/         # Private raw trial files (ignored)
docs/             # Methods, known limitations and checklist
tests/            # Regression tests for score replay
```

## Setup (Windows / VS Code)

Python 3.12–3.15 may work depending on prebuilt package availability. This
repository uses *unpinned lower-bound dependencies* so pip can select available
wheels. We did not validate every Python version on Windows.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m pytest -q
```

### Reproduce the archived first scoring comparison

```powershell
.\.venv\Scripts\python.exe -m sports_motion.report
.\.venv\Scripts\python.exe -m sports_motion.plots
```

The `outputs/replayed/` folder will contain:
`score_comparison.csv`, `score_comparison.png`, `summary.txt` and
`aslr_compensation.png`. Input is **derived measurements**, not the raw trials.

### Inspect your own Motive CSV

Place consented CSV files in a private `data/raw/` folder, then run:

```powershell
.\.venv\Scripts\python.exe scripts/inspect_motive.py data/raw/your-trial.csv Marianne
```

Do **not** expect the above inspection utility to reconstruct the archived
feature table. That original signal extraction is not available here.

## Methodological and privacy notes

- Scores of 0 for pain/clearing cannot be inferred from XYZ marker positions.
- The FMS guide provides descriptive grading criteria, not the 90-degree squat
  or 5-degree compensation thresholds used in the prototype.
- A high shoulder–pelvis motion correlation does not prove an acceptable push-up.
- CTW measures pattern similarity, not correct technique or FMS grade.
- Public repository should **not** contain raw OptiTrack recordings,
  classroom grading photographs, participants' identity mapping, or the scanned
  copyrighted FMS instruction sheet without authorization.

More details: [Exercise clustering](docs/EXERCISE_CLUSTERING.md) ·
[Methodology](docs/METHODOLOGY.md) ·
[Reproducibility](docs/REPRODUCIBILITY.md) ·
[Raw data guidance](data/raw_README.md).

## Attributions

OptiTrack Motive exports: [official CSV documentation](https://docs.optitrack.com/motive/data-export/data-export-csv).
FMS scoring reference: instructional handout supplied during the internship;
no scanned copy distributed in this repository. Refer to the authorized FMS
materials for complete scoring instructions.

## License

Code: Derived data are teaching examples.
