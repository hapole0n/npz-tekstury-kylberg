"""Numbers quoted in the two README files, each next to its place in results.json."""

import re
import subprocess

import pytest


def _percent(value: float) -> str:
    return f"{100 * value + 1e-9:.1f}"


def _numbers(r: dict) -> dict[str, list[str]]:
    final, splits, shift, rows = r["final"], r["splits"], r["shift"], r["comparison"]["candidates"]
    curve = {c["features"]: c for c in r["curve"]}
    size = r["grain_size"]
    ratio = size["contrast_ksrd_to_kylberg"].values()
    three, one = splits["chosen, 3 of 4 photos"], splits["chosen, 1 of 4 photos"]
    return {
        "test": [
            str(final["test"]["hits"]),
            _percent(final["test"]["accuracy"]),
            _percent(final["test"]["ci95_photos"][0]),
        ],
        "external": [str(final["external"]["hits"]), _percent(final["external"]["accuracy"])],
        "loss": [f"{100 * (final['test']['accuracy'] - final['external']['accuracy']):.0f}"],
        "folds": [f"{1200 * r['comparison']['chosen']['cv']:.0f}", _percent(r["comparison"]["chosen"]["cv"])],
        "every photo": [str(r["every_photo"]["hits"]), _percent(r["every_photo"]["accuracy"])],
        "range": [_percent(f(c[k] for c in rows)) for k in ("test", "external") for f in (min, max)],
        "splits": [_percent(s[k]["mean"]) for s in (three, one) for k in ("random", "by_photo")],
        "gap": [_percent(one["random"]["mean"] - one["by_photo"]["mean"])],
        "distance": [f"{f(shift[k].values()):.1f}" for k in ("distance_test", "distance_external") for f in (min, max)],
        "scaled": [_percent(shift[k]) for k in shift if not k.startswith("distance")],
        "contrast": [f"{f(ratio):.2f}" for f in (min, max)],
        "grain size": [_percent(size[f"LDA, {k}"]) for k in ("same distances", "doubled in KSRD")],
        "curve": [_percent(curve[n]["test"]) for n in (9, 3)],
    }


@pytest.mark.parametrize("name", ["README.md", "README.pl.md"])
def test_quoted_numbers_are_measured(root, results, name):
    text = (root / name).read_text(encoding="utf-8").replace(",", ".")
    missing = {part: [v for v in values if v not in text] for part, values in _numbers(results).items()}
    assert not {k: v for k, v in missing.items() if v}


def test_always_white_rice_is_as_good(results):
    """The sentence in the introduction of both README files."""
    external = results["final"]["external"]
    assert external["hits"] == sum(external["confusion"][4])


def test_no_local_paths(root):
    try:
        out = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], check=True, capture_output=True, text=True)
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("not a git clone")
    pattern = re.compile(r"[A-Z]:[\\/]+Users[\\/]+\w+|/Users/\w+/|/home/\w+/")
    kinds = {".md", ".py", ".json", ".toml", ".yml", ".cff", ".ipynb", ".csv", ".tex", ".txt"}
    files = [root / f for f in out.stdout.split("\0") if f and not f.endswith("test_readme_numbers.py")]
    texts = [f for f in files if f.suffix in kinds and f.is_file()]
    assert not [f.name for f in texts if pattern.search(f.read_text(encoding="utf-8", errors="ignore"))]
