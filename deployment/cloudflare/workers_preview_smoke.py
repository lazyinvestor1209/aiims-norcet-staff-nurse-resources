"""Credential-free HTTP checks against the Wrangler local preview."""
import json
import subprocess
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PUBLIC = HERE / "public"
BASE = "http://127.0.0.1:8787"


def get(path, expected=200):
    req = Request(BASE + path, headers={
        "User-Agent": "GovPrepDeploymentSmoke/1.0",
        "Cache-Control": "no-cache",
    })
    try:
        response = urlopen(req, timeout=5)
    except HTTPError as error:
        response = error
    with response:
        assert response.status == expected, (path, response.status, expected)
        return response.read(), response.headers


def wait_until_ready():
    for _ in range(120):
        try:
            get("/")
            return
        except (URLError, TimeoutError, AssertionError):
            time.sleep(1)
    raise RuntimeError("Local Worker did not become ready")


def main():
    config = json.loads((ROOT / "wrangler.jsonc").read_text())
    assert config["workers_dev"] is False and config["preview_urls"] is True
    assert not {"route", "routes", "main", "account_id", "vars", "triggers"}.intersection(config)
    assert config["assets"]["directory"] == "./deployment/cloudflare/public"
    wait_until_ready()
    body, headers = get("/?library=1")
    assert body == (PUBLIC / "index.html").read_bytes()
    assert "noindex" in headers.get("X-Robots-Tag", "").lower()
    assert headers.get("X-Content-Type-Options") == "nosniff"
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    required = (
        "study-metrics.json", "source-audit.json", "title-audit.json", "site-catalog.json",
        "question-index/manifest.json", "question-index/Nursing-Foundations.json",
        "source-cache/Chapters/NORCET-Full-Chapter-Index.md",
        "app.js", "quiz.js", "styles.css",
    )
    for path in required:
        body, headers = get("/" + path + "?build=" + commit)
        assert body == (PUBLIC / path).read_bytes(), path
        if path.endswith(".json"):
            assert "application/json" in headers.get("Content-Type", "").lower(), path
        elif path.endswith(".js"):
            assert "javascript" in headers.get("Content-Type", "").lower(), path
        elif path.endswith(".css"):
            assert "text/css" in headers.get("Content-Type", "").lower(), path
        if path == "study-metrics.json":
            assert json.loads(body)["sourceCommit"] == commit
    # Query routing and old .html links remain navigable; absent banks are real 404s.
    body, _ = get("/about.html")
    assert body == (PUBLIC / "about.html").read_bytes()
    for path in ("/source-cache/Chapters/absent-deployment-smoke.md",
                 "/Drafts/unreleased-study.md", "/deployment/cloudflare/build.py",
                 "/source-cache/Evidence/unreleased.md", "/services/weekly-competition/server.cjs"):
        _, _ = get(path, expected=404)
    print("Local Cloudflare Worker exact sourceCommit, static assets, query route, headers and 404 boundaries passed:", commit)


if __name__ == "__main__":
    main()
