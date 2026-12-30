#!/usr/bin/env python3
"""Build a Cloudflare Pages candidate without changing the GitHub Pages pipeline."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from seo import add_seo_metadata
from public_index_policy import validate_public_index_policy
from trust import apply_trust_footers

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SITE = ROOT / "website"
OUTPUT = HERE / "public"
MAX_FILES = 20_000
MAX_BYTES = 25 * 1024 * 1024
PUBLIC_EXTENSIONS = {
    ".html", ".css", ".js", ".mjs", ".json", ".svg", ".png", ".jpg",
    ".jpeg", ".gif", ".webp", ".avif", ".bmp", ".ico", ".woff", ".woff2",
    ".ttf", ".otf", ".webmanifest", ".txt", ".xml", ".md",
}
REQUIRED = ("index.html", "site-catalog.json", "ssc-catalog.json", "study-metrics.json", "master-series-catalog.json",
            "study-home-metrics.json", "source-audit.json", "title-audit.json",
            "source-cache/Chapters/NORCET-Full-Chapter-Index.md")


def public_file(relative):
    """Keep learner assets and generated snapshots; never package build/test code."""
    parts = relative.parts
    if any(part.startswith(".") or part in {"__pycache__", "node_modules"}
           for part in parts):
        return False
    if parts[0] in {"source-cache", "media-cache"}:
        # The canonical build defines these public namespaces, including Markdown.
        return relative.suffix.lower() in PUBLIC_EXTENSIONS
    if any(part in {"tests", "test", "fixtures"} for part in parts[:-1]):
        return False
    if relative.name.lower().endswith((".test.js", ".spec.js", ".test.mjs", ".spec.mjs")):
        return False
    if relative.suffix.lower() == ".md":
        return False
    return relative.suffix.lower() in PUBLIC_EXTENSIONS


def package(site, destination, source_commit):
    for item in REQUIRED:
        if not (site / item).is_file():
            raise RuntimeError(f"Missing required generated asset: {item}")
    metrics = json.loads((site / "study-metrics.json").read_text(encoding="utf-8"))
    if metrics.get("sourceCommit") != source_commit:
        raise RuntimeError("Generated inventory does not match checkout commit")
    home_metrics = json.loads((site / "study-home-metrics.json").read_text(encoding="utf-8"))
    if (home_metrics.get("sourceCommit") != source_commit or home_metrics.get("homeSummary") is not True
            or any(home_metrics.get(key) != metrics.get(key) for key in ("schema", "totals", "banks", "missionGoal"))):
        raise RuntimeError("Home inventory does not match the generated full inventory")
    master_inventory = json.loads((site / "master-series-catalog.json").read_text(encoding="utf-8"))
    if (set(master_inventory) != {"schema", "sourceCommit", "generatedAt", "masterSeries"}
            or master_inventory != {key: metrics.get(key) for key in ("schema", "sourceCommit", "generatedAt", "masterSeries")}
            or not isinstance(master_inventory["masterSeries"], dict)):
        raise RuntimeError("Master series inventory does not match the generated full inventory")
    # Validate parseability, not clinical accuracy or independent question counts.
    for name in ("site-catalog.json", "ssc-catalog.json", "source-audit.json", "title-audit.json"):
        json.loads((site / name).read_text(encoding="utf-8"))
    count = size = 0
    for src in sorted(site.rglob("*")):
        if src.is_symlink():
            raise RuntimeError(f"Unexpected symlink in public website: {src}")
        relative = src.relative_to(site)
        if not src.is_file() or not public_file(relative):
            continue
        length = src.stat().st_size
        if length > MAX_BYTES:
            raise RuntimeError(f"Cloudflare asset exceeds 25 MiB: {relative}")
        dest = destination / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        count += 1
        size += length
    for name in ("404.html", "_headers"):
        if (destination / name).exists():
            raise RuntimeError(f"Existing website {name} needs explicit reconciliation")
        shutil.copyfile(HERE / name, destination / name)
        count += 1
        size += (destination / name).stat().st_size
    if count > MAX_FILES:
        raise RuntimeError(f"Cloudflare free-plan limit exceeded: {count} files")
    for item in REQUIRED:
        if not (destination / item).is_file():
            raise RuntimeError(f"Required asset was not packaged: {item}")
    return count, size


def main():
    # Intended for an exact fresh Git checkout, including Cloudflare's Git build.
    # Never silently package dirty tracked files under an unrelated commit SHA.
    if subprocess.check_output(
        ["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT,
        text=True
    ).strip():
        raise RuntimeError("Tracked checkout is dirty; build a clean candidate instead")
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    subprocess.run(["python3", str(SITE / "build-site-data.py")], cwd=ROOT, check=True)
    with tempfile.TemporaryDirectory(prefix="candidate-", dir=HERE) as temp:
        stage = Path(temp) / "public"
        stage.mkdir()
        count, size = package(SITE, stage, commit)
        apply_trust_footers(stage)
        add_seo_metadata(stage)
        validate_public_index_policy(stage)
        size = sum(p.stat().st_size for p in stage.rglob("*") if p.is_file())
        if OUTPUT.is_symlink() or (OUTPUT.exists() and not OUTPUT.is_dir()):
            raise RuntimeError("Unsafe Cloudflare output path")
        if OUTPUT.exists():
            shutil.rmtree(OUTPUT)
        stage.rename(OUTPUT)
    print(f"Cloudflare candidate {commit}: {count} files, {size:,} bytes")
    print(f"Publish ONLY {OUTPUT.relative_to(ROOT)}; no deployment performed.")


if __name__ == "__main__":
    main()
