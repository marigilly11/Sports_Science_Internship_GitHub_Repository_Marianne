# Methods, scope, and limitations

## Study

Two participants performed Active Straight-Leg Raise (ASLR; both sides),
Overhead Deep Squat (standard and modified), and Trunk Stability Push-Up
(standard and modified). Three separate earlier exercise recordings included
curls, push-ups, and jumping jacks; earlier clustering work used unsupervised
movement similarity (CTW) and a subsequent hybrid feature comparison.

## FMS grading

An instructor assessed six final condition-level scores (ASLR left/right,
modified squat, modified push-up for each participant = eight total). The
archived automated *proxy* scored six conditions and abstained on two modified
push-ups: five of six provisional predictions agreed with the instructor.

- ASLR: approximation of raised ankle position along the stationary thigh.
  ASIS is not directly observed from skeleton-bone coordinates; resting-limb
  neutrality and pain must be checked separately. On Subject B left ASLR,
  algorithm predicted 2 and the instructor assigned 1. This remains unresolved.
- Modified squat: included knee-angle proxy with 90-degree threshold to label
  a 1 or 2. This is an engineering approximation, NOT the FMS squat score rule.
- Push-up: shoulder/hip motion correlation and candidate motion onset can be
  calculated; official FMS score is unavailable without checking the required
  hand placement, successful whole-body lift, spinal lag and pain/clearing.

The grade references are never used as predictor inputs. No test-set or
cross-validation exists with only two subjects. Five-of-six in-sample agreement
must not be interpreted as generalizable classification accuracy.

## Stationary-leg analysis

Saved bilateral measurements include moving and stationary leg knee angles,
stationary knee/ankle displacement and pelvic orientation. Proposed tolerances
of 5 degrees and 20 mm are researcher-selected flags, not official FMS
thresholds. Subject A's left ASLR exceeded these tolerances; Subject B's left
ASLR did not. Consequently this analysis did not explain the mismatch.

## CTW and prior exploratory clustering

The earlier exercise clustering analysis detected 57 repetitions across six
participant-by-activity files. The reported hybrid grouping agreed with the
CTW-only grouping on 56 of 57 repetitions, but five of six clusters isolated
singletons and results were sensitive to removing questionable segments.
The CTW algorithm from those earlier runs is **not included** in this release:
the previous analysis was exploratory and its original executable environment
is not available for independent verification here. We do not present saved
CTW distances as externally validated or fully reproducible.

## Ethics and provenance

`data/reference/` contains renamed/pseudonymized *derived measurements*, not
raw participant motion capture files. Request participant and instructor
permission before sharing participant-level recordings, score images or any
additional identity keys. A teaching handout PDF may have restrictions on
redistribution; link to an authorized source rather than publishing the scan.
