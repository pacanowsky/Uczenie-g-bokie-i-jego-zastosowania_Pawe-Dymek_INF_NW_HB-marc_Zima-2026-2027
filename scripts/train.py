"""Porównanie wariantów YOLO11n bez zaglądania do zbioru testowego."""

import argparse
import os
from pathlib import Path

os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")
import torch
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[1]
VARIANTS = {
    "base": {},
    "augment": {"hsv_v": 0.3, "fliplr": 0.5},
    "scratch": {"pretrained": False},
    "large": {"imgsz": 960},
}


def train(variant, seed, epochs, batch, device):
    settings = dict(
        data=str(ROOT / "data/yolo/data.yaml"),
        project=str(ROOT / "runs"),
        name=f"{variant}_{seed}",
        device=device,
        epochs=epochs,
        batch=batch,
        imgsz=640,
        seed=seed,
        workers=0,
        optimizer="AdamW",
        lr0=0.001,
        warmup_epochs=1.0,
        patience=0,
        plots=False,
        amp=False,
        cache=False,
        mosaic=0.0,
        close_mosaic=0,
        fliplr=0.0,
        hsv_h=0.0,
        hsv_s=0.0,
        hsv_v=0.0,
        translate=0.0,
        scale=0.0,
        pretrained=True,
        nbs=batch,
    )
    settings.update(VARIANTS[variant])
    if (ROOT / "runs" / settings["name"]).exists():
        raise FileExistsError(
            f"Katalog {settings['name']} już istnieje. Zachowaj poprzedni wynik przed powtórzeniem."
        )
    model = YOLO("yolo11n.pt" if settings["pretrained"] else "yolo11n.yaml")
    model.train(**settings)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=VARIANTS)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--epochs", type=int, default=12)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument(
        "--device",
        default="mps"
        if torch.backends.mps.is_available()
        else "0"
        if torch.cuda.is_available()
        else "cpu",
    )
    args = parser.parse_args()
    train(**vars(args))
