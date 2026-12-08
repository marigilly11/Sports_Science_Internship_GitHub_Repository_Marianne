# Earlier exercise repetition clustering (archived report only)

The earlier phase used two participants performing curls, conventional push-ups,
and jumping jacks. An exploratory segmentation found 57 repetitions. The
reported two-cluster assignments after adding biomechanical features were:

| Activity | Subject | Cluster containing rep 1 | Alternative cluster |
|---|---|---|---|
| Curls | A | 1–6 | 7–10 |
| Curls | B | 1–3, 5–9 | 4, 10 |
| Push-ups | A | 1–9 | 10 |
| Push-ups | B | 1–8 | 9 |
| Jumping jacks | A | 1–10 | 11 |
| Jumping jacks | B | 1–6 | 7 |

The published cluster labels are **not** correctness labels; "cluster
containing repetition 1" is just a naming convention. Five of six original
analyses produced a singleton cluster, and exclusions of flagged segments
altered some assignments. All above entries are a transcription of earlier
exploratory results; no original CTW pairwise distances or prior segmentation
code are distributed here. `scripts/optional_ctw.py` is a **new independent
educational implementation**, not exact reproduction of the original run.
