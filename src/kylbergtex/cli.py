"""Command line: kylbergtex info | reproduce | experiments | features."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import data, experiments


def _info(_: argparse.Namespace) -> int:
    for key, value in experiments.describe(data.load()).items():
        print(f"{key:20s} {value}")
    return 0


def _table(title: str, block: dict) -> None:
    print(f"\n{title}: {block['hits']} right, {100 * block['accuracy']:.1f}%")
    for c, row in enumerate(block["confusion"]):
        if sum(row):
            answers = sorted(((n, data.CLASSES[j]) for j, n in enumerate(row) if n), reverse=True)
            print(f"  {data.CLASSES[c]:13s} -> " + ", ".join(f"{name} {n}" for n, name in answers))


def _reproduce(args: argparse.Namespace) -> int:
    """Trains the chosen classifier again and compares the counts with results.json."""
    stored = json.loads((data.find_root() / "results.json").read_text(encoding="utf-8"))
    chosen = stored["comparison"]["chosen"]
    now = experiments.final(data.load(), chosen)
    print(f"{chosen['model']}, {chosen['features'] or 'all distinct'} features: {', '.join(now['kept'])}")
    _table("Photos set aside (Kylberg)", now["test"])
    _table("Second dataset (KSRD)", now["external"])
    same = all(abs(now[k]["hits"] - stored["final"][k]["hits"]) <= args.tolerance for k in ("test", "external"))
    print("\nthe same as results.json" if same else "\nNOT the same as results.json")
    return 0 if same else 1


def _experiments(args: argparse.Namespace) -> int:
    experiments.run(args.out or data.find_root() / "results.json", args.parts or None)
    return 0


def _features(args: argparse.Namespace) -> int:
    import numpy as np
    from PIL import Image

    from .features import extract

    values = extract(np.asarray(Image.open(args.image).convert("L")))
    for name, value in values.items():
        print(f"{name}\t{value:.6g}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="kylbergtex", description="Ten materials told apart by texture.")
    sub = p.add_subparsers(required=True)
    sub.add_parser("info", help="sizes of the tables").set_defaults(run=_info)
    r = sub.add_parser("reproduce", help="train the chosen classifier and test it on both datasets")
    r.add_argument("--tolerance", type=int, default=2, help="regions that may differ from results.json")
    r.set_defaults(run=_reproduce)
    e = sub.add_parser("experiments", help="measure everything again and write results.json")
    e.add_argument("parts", nargs="*", help="data comparison final every_photo splits curve shift grain_size")
    e.add_argument("--out", type=Path)
    e.set_defaults(run=_experiments)
    f = sub.add_parser("features", help="271 texture features of any picture, without MaZda")
    f.add_argument("image", type=Path)
    f.set_defaults(run=_features)
    args = p.parse_args(argv)
    return args.run(args)
