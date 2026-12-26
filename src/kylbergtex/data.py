"""Tables of the coursework: MaZda features of the Kylberg regions and of the second dataset, KSRD.

The images are not in the repository. Every row is one region of 75 x 75 pixels.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

CLASSES = (
    "lentils",
    "linseed",
    "oatmeal",
    "pearl sugar",
    "white rice",
    "arborio rice",
    "sesame",
    "sand",
    "grass",
    "granite",
)
FEATURES = "lab10/wynik/data_full.csv"
INDEX = "lab10/wynik/data_full_indeks.csv"
SPLIT = "lab10/wynik/podzial_zdjec.csv"
EXTERNAL = "lab10/wynik/data_zewn.csv"
EXTERNAL_INDEX = "lab10/wynik/mapa_zewn.csv"


@dataclass(frozen=True)
class Table:
    """Features (one row per region), class number, photo and whether the photo was set aside for the test."""

    x: pd.DataFrame
    y: np.ndarray
    photo: np.ndarray
    test: np.ndarray

    def __len__(self) -> int:
        return len(self.y)


def find_root(start: Path | None = None) -> Path:
    """Folder of the clone: the first parent that holds the table of features."""
    here = Path(start or Path.cwd()).resolve()
    for folder in (here, *here.parents, *Path(__file__).resolve().parents):
        if (folder / FEATURES).is_file():
            return folder
    raise FileNotFoundError(f"{FEATURES} not found, run the command inside a clone of the repository")


def _read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, sep=";")


def _texture_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Without the label F and without the columns of MaZda that begin with _ and only count pixels."""
    return frame[[c for c in frame.columns if c != "F" and not c.startswith("_")]].astype(float)


def load(root: Path | None = None) -> Table:
    """1600 regions of ten classes. Four photos per class, 40 regions per photo."""
    root = root or find_root()
    raw, index, split = _read(root / FEATURES), _read(root / INDEX), _read(root / SPLIT)
    if not (raw["F"].to_numpy() == index["F"].to_numpy()).all():
        raise ValueError("the table of features and its index do not belong together")
    role = index.merge(split, on=["klasa", "zdjecie"], how="left", suffixes=("", "_plan"))
    return Table(
        x=_texture_columns(raw),
        y=raw["F"].to_numpy(),
        photo=index["zdjecie"].to_numpy(),
        test=(role["zbior_plan"] == "test").to_numpy(),
    )


def load_external(root: Path | None = None) -> tuple[pd.DataFrame, np.ndarray, np.ndarray]:
    """540 regions of six classes from KSRD: features, class number, rotation in degrees."""
    root = root or find_root()
    raw, index = _read(root / EXTERNAL), _read(root / EXTERNAL_INDEX)
    if not (raw["F"].to_numpy() == index["klasa_nr"].to_numpy() - 1).all():
        raise ValueError("the table of KSRD and its index do not belong together")
    return _texture_columns(raw), raw["F"].to_numpy(), index["orientacja"].to_numpy()
