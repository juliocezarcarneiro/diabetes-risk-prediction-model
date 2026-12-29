import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT), str(ROOT / "app")]
import risk
import train


def test_age_groups_follow_the_survey():
    assert [risk.age_group(a) for a in (18, 24, 25, 29, 30, 79, 80, 99)] == [1, 1, 2, 2, 3, 12, 13, 13]


def test_worse_answers_never_lower_the_chance():
    start = dict(weight_lb=160, height_in=66, age=45, high_bp=False, general_health="Good", high_chol=False)
    base = risk.chance(**start)
    for change in ({"weight_lb": 220}, {"age": 65}, {"high_bp": True}, {"general_health": "Poor"}, {"high_chol": True}):
        assert risk.chance(**{**start, **change}) > base
    assert risk.chance(**{**start, "general_health": "Excellent"}) < base


def test_no_test_person_was_seen_in_training():
    (a, _), (b, _), (c, _) = train.split()
    assert not (set(a.index) | set(b.index)) & set(c.index)


def test_the_app_gives_the_score_in_the_readme():
    """Runs the app's own sum over the people kept aside, one by one."""
    _, _, (test, y) = train.split()
    m = risk.MODEL
    total = m["intercept"] + sum((test[q] - mean) / scale * w for q, mean, scale, w in zip(m["questions"], m["mean"], m["scale"], m["weight"]))
    flagged = 1 / (1 + 2.718281828459045 ** -total) >= m["cut"]
    saved = json.loads((ROOT / "results.json").read_text())["app"]
    assert abs(flagged[y == 1].mean() - saved["recall"]) < 0.002
    assert abs(flagged.mean() - saved["flagged"]) < 0.002
