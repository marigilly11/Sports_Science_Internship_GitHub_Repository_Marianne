# FMS scoring project: professor comparison (NO CTW)

This edition keeps the **first** published score comparison rather than the later revised raw ASLR method.

## Two different tasks, intentionally separated

- `compare_professor.py` replays the *saved numeric measurements* for ASLR and squat, computes current push-up proxies from the four push-up Motive CSVs in `data/`, and compares these results to the professor's recorded scores. Its push-up proxy score, method, status, and match columns are refreshed from the raw analysis. The manually verified ASLR neutrality observation below caps Marianne's left-side proxy at 1. The professor's numeric scores remain labels, but that qualitative neutrality observation is an explicit scoring input.
- `run_raw.py` calculates motion proxies from the original CSVs. The results can differ (including Marianne's right ASLR). It saves movement plots and stationary-leg measures. A manually verified non-neutral stationary leg caps that repetition's ASLR proxy at 1; unverified trials retain the landmark proxy and are marked for manual review.

## Setup in VS Code on Windows / Python 3.15

1. Extract the ZIP and open the `FMS_Professor_Comparison_Code` folder in VS Code.
2. Open **Terminal > New Terminal**.
3. Create a virtual environment: `py -3.15 -m venv .venv`
4. Install libraries: `.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt`
5. Put the four push-up recordings in a `data` folder next to the scripts, then reproduce the comparison plus compensation report: `.\.venv\Scripts\python.exe compare_professor.py`
6. Find the output in `results/original_scores_with_stationary_leg_review.csv`, `results/stationary_leg_compensation_summary.csv`, and `results/original_professor_comparison.png`.

To reanalyze all activities from raw CSVs, copy the 12 FMS recordings into `data` **keeping the filenames unchanged**. Then run:

```
.\.venv\Scripts\python.exe run_raw.py --input data --out raw_results
```

## Scoring policy

- ASLR ankle-projection engineering bands: ratio under 0.5 => provisional 3; between 0.5 and 1 => provisional 2; above 1 => provisional 1. Hip is a proxy for the bony ASIS landmark. `aslr.py` records manually verified stationary-leg neutrality separately from this landmark proxy. The confirmed non-neutral observation for Marianne's left ASLR is stored in `MANUAL_STATIONARY_LEG_NEUTRALITY` and caps the proxy at 1. Other unlisted trials remain unverified; no numeric neutrality threshold is inferred from this small dataset.
- Squat: included knee angle <= 90 degrees => provisional modified score 2, otherwise 1. This is **not an official FMS threshold**.
- Push-ups: `run_raw.py` attempts a **kinematic assessment proxy** using the female FMS challenge ladder: a successful standard (chin-level) attempt maps to 3; if that is not detected, a successful modified (clavicle-level) attempt maps to 2; if neither qualifies, the proxy is 1. A repetition must include bilateral elbow extension to at least 160 degrees as well as a coordinated torso rise and lowering phase. The highest-level result is written as `assessment_proxy_score` on both condition rows. The program infers chin/clavicle challenge level from the standard/modified filename and does not verify thumb-to-landmark alignment. Detection thresholds are experimental, sparse/missing markers are flagged, and pain is not assessed; the result is not an official FMS score.
- Stationary-leg motion flags use **experimental** thresholds (5 degrees knee/hip change, 20 mm knee/ankle vertical displacement, 5 degrees pelvic change). A lack of a threshold flag does not establish neutrality. The manual neutrality annotation is a separate, user-verified criterion input, not an automatically inferred result; pain remains unassessed, and scores are not official FMS scores.
- Professor numeric scores are separate reference labels in `professor_reference_scores.csv` and the preserved original measurements table. The manually verified ASLR neutrality observation is separate from those numeric labels and is used as a scoring criterion input.

## Interpretation

The original 5 of 6 agreement is a **historical reconstructed proxy comparison**, not evidence of independently validated accuracy. Marianne's left ASLR landmark proxy is 2, but the manually verified non-neutral stationary leg caps the adjusted proxy at 1. Because the manual observation is an input, that match is not an independent algorithm prediction.

There are only two participants. Do not train and report accuracy on the same eight scores as if the model independently predicted them. A teacher-calibrated model can be investigated later, but needs new independent participants/trials for evaluation.
