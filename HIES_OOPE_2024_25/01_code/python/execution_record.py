"""Record the machine and the hashes for a run.

The raw survey files are hashed only when this is called with --raw.
A synthetic check does not claim to be the real-data manifest.
"""

import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy
import pandas
import scipy
import sklearn

import oope_config as C


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _r_version():
    try:
        out = subprocess.run(["R", "--version"], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return "R not found"
    line = (out.stdout or out.stderr).splitlines()
    return line[0] if line else "R not found"


def environment_text():
    lines = [
        f"python: {sys.version.split()[0]}",
        f"python_build: {platform.python_implementation()} {platform.python_version()}",
        f"os: {platform.platform()}",
        f"machine: {platform.machine()}",
        f"numpy: {numpy.__version__}",
        f"scipy: {scipy.__version__}",
        f"pandas: {pandas.__version__}",
        f"sklearn: {sklearn.__version__}",
        f"r: {_r_version()}",
        f"seed: {C.SEED}",
        f"rep_seeds: {','.join(str(s) for s in C.REP_SEEDS)}",
        f"n_boot_fixed: {C.N_BOOT_FIXED}",
        f"n_boot_refit: {C.N_BOOT_REFIT}",
        f"propensity_clip: {C.PROPENSITY_CLIP[0]},{C.PROPENSITY_CLIP[1]}",
        "note: package versions on this machine. Not a real-data run by itself.",
    ]
    return "\n".join(lines) + "\n"


def write_environment():
    path = Path(__file__).resolve().parents[1] / "environment.txt"
    path.write_text(environment_text())
    return path


def write_manifest(output_dir, include_raw=False):
    code = Path(__file__).resolve().parent
    files = sorted(code.glob("*.py")) + sorted((code.parent / "tests").glob("*.py"))
    payload = {
        "created": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "kind": "real-data" if include_raw else "synthetic-or-code",
        "seed": C.SEED,
        "rep_seeds": list(C.REP_SEEDS),
        "scripts": {p.name: _sha256(p) for p in files},
        "outputs": {},
    }
    out = Path(output_dir)
    if out.exists():
        for p in sorted(out.glob("*")):
            if p.is_file() and p.name != "run_manifest.json":
                payload["outputs"][p.name] = _sha256(p)
    if include_raw:
        raw = C.RAW / "stata"
        payload["raw"] = {p.name: _sha256(p) for p in sorted(raw.glob("*.dta"))}
    path = out / "run_manifest.json"
    out.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n")
    return path


if __name__ == "__main__":
    env = write_environment()
    print(env)
