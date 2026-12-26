"""results.json: the choice followed the rule, and the stored counts can be repeated."""

import numpy as np

from kylbergtex import experiments
from kylbergtex.cli import main


def test_choice_ignores_the_test_columns(results):
    block = results["comparison"]
    assert experiments.choose(block["candidates"]) == block["chosen"]
    hidden = [{**c, "test": 0, "external": 0} for c in block["candidates"]]
    again = experiments.choose(hidden)
    assert (again["model"], again["features"]) == (block["chosen"]["model"], block["chosen"]["features"])


def test_stored_counts_can_be_repeated(results, table):
    now = experiments.final(table, results["comparison"]["chosen"])
    assert now["kept"] == results["final"]["kept"]
    for part in ("test", "external"):
        assert abs(now[part]["hits"] - results["final"][part]["hits"]) <= 2


def test_confusions_add_up(results):
    for block, n in (
        (results["final"]["test"], 400),
        (results["final"]["external"], 540),
        (results["every_photo"], 1600),
    ):
        m = np.array(block["confusion"])
        assert m.sum() == n
        assert np.trace(m) == block["hits"]


def test_command_line(capsys):
    assert main(["reproduce"]) == 0
    assert "Second dataset" in capsys.readouterr().out
