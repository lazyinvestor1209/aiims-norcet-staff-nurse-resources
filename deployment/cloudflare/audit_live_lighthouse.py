#!/usr/bin/env python3
"""Read-only Lighthouse lab audit of all JustMockAI public sitemap routes.

No account, login, test attempts, ad interactions, or private student data.
HTTP status/timing is not a substitute for these lab scores.
"""
import argparse
import csv
import json
import functools
import http.server
import threading
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

SITEMAP = "https://www.justmockai.com/sitemap.xml"
ORIGINS = {"www.justmockai.com", "justmockai.com"}
EXTRA = ["https://www.justmockai.com/", "https://justmockai.com/?progress=1"]
CATEGORIES = ("performance", "accessibility", "best-practices", "seo")
METRICS = ("first-contentful-paint", "largest-contentful-paint", "total-blocking-time", "cumulative-layout-shift", "speed-index")
BLOCKED_ADS = ("*googlesyndication.com*", "*doubleclick.net*", "*googleadservices.com*", "*googletagservices.com*")

def public_url(u):
    parsed = urlsplit(u)
    return parsed.scheme == "https" and parsed.netloc in ORIGINS and not parsed.fragment

def sitemap_urls(candidate=None):
    if candidate:
        root = ET.parse(candidate / 'sitemap.xml').getroot()
    else:
        with urllib.request.urlopen(SITEMAP, timeout=30) as response:
            if not public_url(response.geturl()):
                raise ValueError("Sitemap redirected outside JustMockAI")
            root = ET.fromstring(response.read(2_000_000))
    urls = list(dict.fromkeys(e.text for e in root.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")))
    if not urls or len(urls) > 250 or not all(u and public_url(u) for u in urls):
        raise ValueError("Empty, oversized, or unexpected sitemap inventory")
    return list(dict.fromkeys(urls + EXTRA))

class CandidateHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def translate_path(self, path):
        target = Path(super().translate_path(path))
        if not target.exists() and target.with_suffix('.html').is_file():
            return str(target.with_suffix('.html'))
        return str(target)


def audit(url, device, binary, output, local_origin=None):
    parsed = urlsplit(url)
    tested_url = local_origin + parsed.path + ('?' + parsed.query if parsed.query else '') if local_origin else url
    args = [binary, tested_url, "--quiet", "--no-enable-error-reporting", "--output=json",
            "--output-path=" + str(output), "--max-wait-for-load=45000",
            "--chrome-flags=--headless --no-sandbox --disable-dev-shm-usage",
            "--only-categories=" + ",".join(CATEGORIES), "--blocked-url-patterns", *BLOCKED_ADS]
    if device == "desktop":
        args.append("--preset=desktop")
    try:
        completed = subprocess.run(args, capture_output=True, text=True, timeout=120)
        if not output.is_file():
            return {"url": url, "device": device, "error": (completed.stderr or "No Lighthouse report")[-500:]}
        data = json.loads(output.read_text(encoding="utf-8"))
        row = {"url": url, "tested_url": tested_url, "device": device, "final_url": data.get("finalDisplayedUrl", ""),
               "lighthouse_version": data.get("lighthouseVersion", ""),
               "error": (data.get("runtimeError") or {}).get("message", "")}
        valid_destination = row["final_url"].startswith(local_origin + "/") if local_origin else public_url(row["final_url"])
        if not row["error"] and (completed.returncode or not valid_destination):
            row["error"] = "Lighthouse did not finish on the approved public host"
        if not row["error"]:
            for key in CATEGORIES:
                score = data.get("categories", {}).get(key, {}).get("score")
                row[key] = round(100 * score) if score is not None else ""
            for key in METRICS:
                row[key] = data.get("audits", {}).get(key, {}).get("numericValue", "")
            if any(row[key] == "" for key in CATEGORIES):
                row["error"] = "Missing Lighthouse category score"
        return row
    except (subprocess.TimeoutExpired, OSError, ValueError) as exc:
        return {"url": url, "device": device, "error": str(exc)[-500:]}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", choices=("mobile", "desktop"), required=True)
    parser.add_argument("--lighthouse", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--candidate-dir", type=Path, help="Audit a packaged local candidate instead of production")
    args = parser.parse_args()
    urls = sitemap_urls(args.candidate_dir)
    server = None
    local_origin = None
    if args.candidate_dir:
        handler = functools.partial(CandidateHandler, directory=str(args.candidate_dir.resolve()))
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        local_origin = f"http://127.0.0.1:{server.server_port}"
        print("Packaged candidate lab (not production):", local_origin)
    args.output.mkdir(parents=True, exist_ok=True)
    rows = []
    fields = ("url", "tested_url", "device", "final_url", "lighthouse_version", *CATEGORIES, *METRICS, "error")
    with (args.output / "summary.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fields)
        writer.writeheader()
        for i, url in enumerate(urls, 1):
            row = audit(url, args.device, args.lighthouse, args.output / f"{i:03d}.json", local_origin)
            rows.append(row)
            writer.writerow(row)
            file.flush()
            print(f"{i}/{len(urls)} {args.device} {url}: {row.get('error') or row.get('performance')}", flush=True)
    if server:
        server.shutdown()
        server.server_close()
    errors = sum(bool(row.get("error")) for row in rows)
    print(f"{len(rows)} URLs audited; {errors} unsuccessful Lighthouse runs.")
    return int(bool(errors))

if __name__ == "__main__":
    sys.exit(main())
