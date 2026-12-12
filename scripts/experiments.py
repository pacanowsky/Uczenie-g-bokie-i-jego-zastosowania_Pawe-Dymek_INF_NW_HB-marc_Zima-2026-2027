"""Uruchom brakujące eksperymenty w ustalonej kolejności."""

import csv
import subprocess
import sys

from train import ROOT, VARIANTS

SEEDS = (42, 43, 44)
EPOCHS = 12


def finished(folder):
    csv_file = folder / "results.csv"
    if not csv_file.is_file():
        return False
    with csv_file.open() as handle:
        return (
            len(list(csv.DictReader(handle))) == EPOCHS
            and (folder / "weights/best.pt").is_file()
        )


if __name__ == "__main__":
    for seed in SEEDS:
        for variant in VARIANTS:
            folder = ROOT / "runs" / f"{variant}_{seed}"
            if finished(folder):
                continue
            print(folder.name, flush=True)
            folder.parent.mkdir(exist_ok=True)
            with folder.with_suffix(".log").open("w") as log:
                subprocess.run(
                    [
                        sys.executable,
                        "scripts/train.py",
                        variant,
                        "--seed",
                        str(seed),
                        "--epochs",
                        str(EPOCHS),
                    ],
                    cwd=ROOT,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    check=True,
                )
