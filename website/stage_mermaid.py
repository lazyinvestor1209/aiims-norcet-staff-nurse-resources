"""Stage an exact, verified, offline copy of Mermaid's upstream lazy ESM build."""
import hashlib
import io
import json
import re
import shutil
import stat
import tempfile
import zipfile
from pathlib import Path

VERSION = "12.3.0"
ARCHIVE_NAME = "mermaid-12.3.0-runtime.zip"
ARCHIVE_SHA256 = "891801aa71a8a7dfd26f2c9641c3d0e0fc7e2a19f4529b6a761904d785b64aa0"
ARCHIVE_BYTES = 1_608_548
FILE_COUNT = 107
TOTAL_BYTES = 5_436_657
MAX_FILE_BYTES = 2_000_000
NOTICES_NAME = "mermaid-12.3.0-third-party-notices.txt"
NOTICES_BYTES = 164_116
NOTICES_SHA256 = "972c3a7b4995b65cb282a522ef377f3e3b6847f69d45f03407cfdcd602017266"
NAME_PATTERN = re.compile(r"chunks/mermaid\.esm\.min/[A-Za-z0-9_.-]+\.mjs")

def _valid_name(name):
    return name in {"mermaid.esm.min.mjs", "LICENSE.txt"} or bool(NAME_PATTERN.fullmatch(name))

def stage_mermaid(root):
    root = Path(root)
    archive = root / "deployment" / "vendor" / ARCHIVE_NAME
    manifest_path = archive.with_suffix(".json")
    if archive.is_symlink() or manifest_path.is_symlink():
        raise RuntimeError("Mermaid vendor source must not be a symlink")
    if archive.stat().st_size != ARCHIVE_BYTES or manifest_path.stat().st_size > 65_536:
        raise RuntimeError("Mermaid vendor source size mismatch")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if (manifest.get("version") != VERSION
            or manifest.get("archive_sha256") != ARCHIVE_SHA256
            or manifest.get("archive_bytes") != ARCHIVE_BYTES):
        raise RuntimeError("Mermaid vendor manifest version or digest mismatch")
    raw = archive.read_bytes()
    if len(raw) != ARCHIVE_BYTES or hashlib.sha256(raw).hexdigest() != ARCHIVE_SHA256:
        raise RuntimeError("Mermaid vendor archive integrity mismatch")
    expected = manifest.get("files")
    if (not isinstance(expected, dict) or len(expected) != FILE_COUNT
            or not {"mermaid.esm.min.mjs", "LICENSE.txt"}.issubset(expected)
            or not all(_valid_name(name) for name in expected)):
        raise RuntimeError("Mermaid vendor manifest has unexpected files")
    if any(not isinstance(meta, dict) or set(meta) != {"bytes", "sha256"}
           or type(meta["bytes"]) is not int or not (0 < meta["bytes"] <= MAX_FILE_BYTES)
           or not isinstance(meta["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", meta["sha256"])
           for meta in expected.values()):
        raise RuntimeError("Mermaid vendor manifest has invalid file metadata")
    if sum(meta["bytes"] for meta in expected.values()) != TOTAL_BYTES:
        raise RuntimeError("Mermaid vendor manifest total size mismatch")

    vendor = root / "website" / "vendor"
    target = vendor / f"mermaid-{VERSION}"
    if vendor.is_symlink() or not vendor.is_dir() or target.is_symlink() or (target.exists() and not target.is_dir()):
        raise RuntimeError("Unsafe Mermaid staging destination")
    notices = vendor / NOTICES_NAME
    if (not notices.is_file() or notices.is_symlink() or notices.stat().st_size != NOTICES_BYTES
            or hashlib.sha256(notices.read_bytes()).hexdigest() != NOTICES_SHA256):
        raise RuntimeError("Mermaid bundled dependency notices integrity mismatch")

    # Never use extractall: inspect every entry, then write only validated bytes
    # to a new directory within the public vendor root.
    with tempfile.TemporaryDirectory(prefix=".mermaid-stage-", dir=vendor) as temp:
        stage = Path(temp) / "runtime"
        stage.mkdir()
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            entries = z.infolist()
            if len(entries) != FILE_COUNT or {e.filename for e in entries} != set(expected):
                raise RuntimeError("Mermaid vendor archive has missing/duplicate/unexpected entries")
            for entry in entries:
                name = entry.filename
                mode = (entry.external_attr >> 16) & 0xFFFF
                meta = expected[name]
                if (not _valid_name(name) or entry.is_dir() or not stat.S_ISREG(mode)
                        or entry.file_size != meta["bytes"] or entry.file_size > MAX_FILE_BYTES
                        or entry.flag_bits & 1):
                    raise RuntimeError(f"Unsafe Mermaid archive entry: {name}")
                data = z.read(entry)
                if len(data) != meta["bytes"] or hashlib.sha256(data).hexdigest() != meta["sha256"]:
                    raise RuntimeError(f"Mermaid vendor file integrity mismatch: {name}")
                destination = stage / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(data)
        if target.exists():
            # A previous *generated* directory only; do not follow symlinks.
            if any(p.is_symlink() for p in target.rglob("*")):
                raise RuntimeError("Unsafe symlink in previous Mermaid runtime")
            shutil.rmtree(target)
        stage.rename(target)
    print(f"MERMAID RUNTIME: {VERSION}, {FILE_COUNT} verified offline files", flush=True)

if __name__ == "__main__":
    stage_mermaid(Path(__file__).resolve().parents[1])
