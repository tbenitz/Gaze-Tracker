#!/usr/bin/env python3
"""Assemble a static Pages artifact with pinned upstream model assets."""
import hashlib
import json
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_site"
MODELS = SITE / "models"
manifest = json.loads((ROOT / "models" / "manifest.json").read_text())
assets = manifest["models"]
assert len(assets) == 10
assert sum(a["size"] for a in assets) == manifest["total_bytes"]
assert manifest["total_bytes"] < 950_000_000
if SITE.exists():
    shutil.rmtree(SITE)
MODELS.mkdir(parents=True)
for name in ("index.html", "MODEL-NOTICES.html"):
    shutil.copyfile(ROOT / name, SITE / name)
shutil.copytree(ROOT / "LICENSES", SITE / "LICENSES")
shutil.copyfile(ROOT / "models" / "manifest.json", MODELS / "manifest.json")
(SITE / ".nojekyll").touch()

def download_model(asset):
    name, url = asset["name"], asset["url"]
    assert re.fullmatch(r"[a-zA-Z0-9_]+\.onnx", name)
    assert url == "https://github.com/PINTO0309/gazelle-dinov3/releases/download/weights/" + name
    target = MODELS / name
    partial = MODELS / (name + ".part")
    print(f"Downloading {name} ({asset['size']:,} bytes)", flush=True)
    subprocess.run([
        "curl", "--fail", "--location", "--silent", "--show-error",
        "--retry", "3", "--retry-all-errors", "--connect-timeout", "20",
        "--max-time", "600", "--output", str(partial), url
    ], check=True)
    if partial.stat().st_size != asset["size"]:
        raise ValueError(f"Incorrect size for {name}")
    sha = hashlib.sha256()
    with partial.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(block)
    if sha.hexdigest() != asset["sha256"]:
        raise ValueError(f"SHA-256 mismatch for {name}")
    partial.replace(target)
    print(f"Verified {name}: {sha.hexdigest()}", flush=True)

with ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(download_model, assets))

total = sum(p.stat().st_size for p in SITE.rglob("*") if p.is_file())
assert total < 1_000_000_000, f"Published site too large: {total:,} bytes"
print(f"Verified all {len(assets)} ONNX assets; Pages artifact is {total:,} bytes.")
