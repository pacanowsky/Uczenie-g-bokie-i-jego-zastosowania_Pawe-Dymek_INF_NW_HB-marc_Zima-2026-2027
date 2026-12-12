"""Keep only original apple photos from Mendeley Data, DOI 10.17632/bdd69gyhv8.1."""

import csv
import hashlib
import io
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parents[1]
archive = root / "tmp/full.zip"
nested = root / "tmp/original.zip"
source = "https://data.mendeley.com/public-api/zip/bdd69gyhv8/download/1"
expected = "f89d67d4c4b24810bcd8406db877db6b1ac9834cea0b0cb56d65acebe59e66ff"
if not archive.exists():
    archive.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["curl", "-fL", "--retry", "3", source, "-o", str(archive)], check=True
    )
with zipfile.ZipFile(archive) as z:
    name = next(n for n in z.namelist() if n.endswith("/Original Image.zip"))
    with z.open(name) as a, nested.open("wb") as b:
        shutil.copyfileobj(a, b, 1024 * 1024)
with nested.open("rb") as f:
    assert hashlib.file_digest(f, "sha256").hexdigest() == expected
rows = []
with zipfile.ZipFile(nested) as z:
    for name in sorted(z.namelist()):
        f = Path(name)
        if "apple" not in f.parent.name.lower() or f.suffix.lower() not in [
            ".jpg",
            ".jpeg",
            ".png",
            ".webp",
            ".bmp",
        ]:
            continue
        d = root / "data/raw/Mendeley" / f.parent.name
        d.mkdir(exist_ok=True, parents=True)
        data = z.read(name)
        with Image.open(io.BytesIO(data)) as im:
            im.verify()
            size = im.size
        (d / f.name).write_bytes(data)
        rows.append((name, *size, hashlib.sha256(data).hexdigest()))
from collections import Counter

print(Counter(Path(r[0]).parent.name for r in rows), len(set(r[-1] for r in rows)))
assert len(rows) > 0
(root / "docs").mkdir(exist_ok=True)
with (root / "docs/apples.csv").open("w", newline="") as fp:
    writer = csv.writer(fp)
    writer.writerow(["file", "width", "height", "sha256"])
    writer.writerows(rows)
if "--clean" in sys.argv:
    nested.unlink()
    archive.unlink()
