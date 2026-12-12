"""Buduje jeden plik HTML, który działa bez serwera i internetu."""

import base64
import json
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
dist = root / "tmp/package/node_modules/onnxruntime-web/dist"
if not dist.exists():
    subprocess.run(
        [
            "npm",
            "install",
            "--prefix",
            str(root / "tmp/package"),
            "onnxruntime-web@1.22.0",
            "--no-fund",
            "--no-audit",
        ],
        check=True,
    )


def encoded(path):
    return base64.b64encode(path.read_bytes()).decode("ascii")


assets = dict(
    model=encoded(root / "web/apple.onnx"),
    wasm=encoded(dist / "ort-wasm-simd-threaded.wasm"),
    loader=encoded(dist / "ort-wasm-simd-threaded.mjs"),
    examples={
        f.name: "data:image/jpeg;base64," + encoded(f)
        for f in (root / "web/samples").glob("*.jpg")
    },
)
html = (root / "index.html").read_text()
html = html.replace(
    "</head>", "<script>window.offline=" + json.dumps(assets) + "</script></head>"
)
html = html.replace(
    '<link rel="stylesheet" href="web/style.css" />',
    "<style>" + (root / "web/style.css").read_text() + "</style>",
)
for url, path in [
    (
        "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/ort.wasm.min.js",
        dist / "ort.wasm.min.js",
    )
] + [
    (f"web/{js}.js", root / f"web/{js}.js")
    for js in ["detect", "line", "app", "results"]
]:
    tag = f'<script src="{url}"></script>'
    assert tag in html, tag
    html = html.replace(
        tag,
        "<script>" + path.read_text().replace("</script>", r"<\/script>") + "</script>",
    )
html = html.replace(
    "</body>", "<!--" + (root / "docs/ONNX-LICENSE.txt").read_text() + "--></body>"
)
(root / "output").mkdir(exist_ok=True)
(root / "output/FreshCheck.html").write_text(html)
