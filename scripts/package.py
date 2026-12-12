"""Portable YOLO archive. Dataset root is the directory containing data.yaml."""

import zipfile
from pathlib import Path

import yaml

root = Path(__file__).resolve().parents[1]
folder = root / "data/yolo"
cfg = yaml.safe_load((folder / "data.yaml").read_text())
cfg.pop("path", None)
path = root / "output/FreshCheck_YOLO.zip"
path.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
    for pattern in ["images/*/*.jpg", "labels/*/*.txt"]:
        for f in sorted(folder.glob(pattern)):
            z.write(f, f.relative_to(folder))
    z.writestr("data.yaml", yaml.safe_dump(cfg, sort_keys=False))
    for f in ["manifest.csv", "audit.json", "SOURCES.md"]:
        z.write(root / "docs" / f, f)
with zipfile.ZipFile(path) as z:
    assert z.testzip() is None
    assert len(z.namelist()) == 1424
    assert "path" not in yaml.safe_load(z.read("data.yaml"))
    for s in ["train", "val", "test"]:
        images = {
            Path(p).stem for p in z.namelist() if p.startswith("images/" + s + "/")
        }
        labels = {
            Path(p).stem for p in z.namelist() if p.startswith("labels/" + s + "/")
        }
        assert images == labels and images
        print(s, len(images))
