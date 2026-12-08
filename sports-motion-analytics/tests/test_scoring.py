from sports_motion.scoring import aslr_landmark_proxy, modified_squat_depth_proxy, pushup_proxy
from sports_motion.report import run


def test_fms_proxy_boundaries():
    assert aslr_landmark_proxy(.49) == 3
    assert aslr_landmark_proxy(.50) == 2
    assert aslr_landmark_proxy(1.0) == 2
    assert aslr_landmark_proxy(1.01) == 1
    assert modified_squat_depth_proxy(64.4) == 2
    assert modified_squat_depth_proxy(112) == 1
    assert pushup_proxy() is None


def test_archived_table(tmp_path):
    data = run(__import__('pathlib').Path('data/reference/fms_first_analysis.csv'), tmp_path)
    scored = data.dropna(subset=['replayed_score'])
    assert len(scored) == 6
    assert (scored.replayed_score == scored.professor_score).sum() == 5
