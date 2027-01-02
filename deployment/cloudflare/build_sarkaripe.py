#!/usr/bin/env python3
"""Build the JustMockAI public-launch artifact, not the legacy preview.

Cloudflare Pages build command: python3 deployment/cloudflare/build_sarkaripe.py
Output: deployment/cloudflare/public
Indexing is limited to explicitly listed canonical public routes in _headers.
No source questions, storage keys, or GitHub Pages assets are modified.
"""
import os
from pathlib import Path

import build
from asset_fingerprints import fingerprint_assets
from legacy_site_notice import apply_legacy_notice
from crawler_links import validate_redirect_file

PUBLIC_HOST = "https://www.justmockai.com"
# Existing public HTML ownership proof issued for the earlier pages.dev URL prefix.
# Preserve this proof for the legacy property; it does not establish verification
# for www.justmockai.com. No new verification token is assumed.
SEARCH_CONSOLE_TAG = '<meta name="google-site-verification" content="MGR2S4-n0xnEVecUZwgQdTa2IpsklqxaPng351V5Qoc" />'
OLD_MARK = '<span>Nursing<span class="brand-accent">Study</span><small>H U B</small></span>'
NEW_MARK = '<span>JustMock<span class="brand-accent">AI</span><small>NURSING</small></span>'
HTML_FILES = (
    "index.html", "about.html", "editorial.html", "privacy.html",
    "terms.html", "contact.html", "study-backup.html", "master-series.html", "404.html",
)
OLD_PREVIEW = "https://govprep-preview.pages.dev/study-backup.html"


def rewrite(path, transform):
    original = path.read_text(encoding="utf-8")
    changed = transform(original)
    if changed != original:
        path.write_text(changed, encoding="utf-8")


def brand(site):
    site = Path(site)
    for name in HTML_FILES:
        path = site / name

        def transform(value):
            if name == "index.html":
                old_count, new_count = value.count(OLD_MARK), value.count(NEW_MARK)
                if old_count + new_count != 1:
                    raise RuntimeError("Review the changed home brand markup before launch")
                if old_count:
                    value = value.replace(OLD_MARK, NEW_MARK)
                value = value.replace(
                    "<title>Nursing Study Hub | Study workspace</title>",
                    "<title>JustMockAI Nursing | NORCET &amp; Staff Nurse Practice</title>",
                )
            if name == "study-backup.html":
                value = value.replace(OLD_PREVIEW, PUBLIC_HOST + "/study-backup.html")
            value = value.replace("Nursing Study Hub", "JustMockAI Nursing")
            return value.replace("GovtPrep", "JustMockAI").replace("GovPrep", "JustMockAI")

        rewrite(path, transform)

    # Exact display-name substitutions only; preserve app/storage identifiers.
    for name in ("app.js", "progress.js", "study-ui.js", "learning-insights.js", "favicon.svg"):
        rewrite(site / name, lambda value: value.replace("Nursing Study Hub", "JustMockAI Nursing"))
    # Backup schema and persisted keys remain compatible with older exports.
    rewrite(site / "study-backup.js", lambda value: value.replace(
        "Choose a valid GovPrep JSON backup.", "Choose a valid JustMockAI JSON backup."
    ))
    # Preserve the legacy flag's main-build guard, but never globally strip
    # noindex: the packaged header file now limits indexing to the exact
    # canonical host and explicitly listed public paths. Preview aliases,
    # backup pages and raw source remain protected.
    if os.environ.get("SARKARIPE_ENABLE_INDEX") == "1":
        if os.environ.get("CF_PAGES") != "1" or os.environ.get("CF_PAGES_BRANCH") != "main":
            raise RuntimeError("Indexing is only allowed for the main Cloudflare build")


def add_search_console_verification(site):
    """Add ownership proof to the main artifact homepage and its exam landing."""
    if os.environ.get("CF_PAGES") != "1" or os.environ.get("CF_PAGES_BRANCH") != "main":
        return

    def transform(html):
        if html.count("</head>") != 1:
            raise RuntimeError("Expected one homepage head closing tag")
        head, rest = html.split("</head>", 1)
        if SEARCH_CONSOLE_TAG in head:
            return html
        return head + "  " + SEARCH_CONSOLE_TAG + "\n</head>" + rest

    # The unauthenticated root route opens the all-exam landing. Keep the
    # same existing ownership proof on both the entry and final page.
    for name in ("index.html", "exams.html"):
        rewrite(Path(site) / name, transform)


def finalize(site):
    brand(site)
    add_search_console_verification(site)
    apply_legacy_notice(site)
    # Fingerprint the final served bytes, after every brand/trust/SEO rewrite.
    assets = fingerprint_assets(site)
    validate_redirect_file(Path(site))
    count = sum(1 for path in Path(site).rglob("*") if path.is_file())
    if count > build.MAX_FILES:
        raise RuntimeError("Fingerprint output exceeds Cloudflare free-plan asset limit")
    print(f"Browser-cache ready: {len(assets)} verified static files ({sum(assets.values()):,} bytes); HTML/data stay revalidated.")
    print("JustMockAI presentation applied; question inventory and IDs unchanged.")


def main():
    build.main()
    finalize(build.OUTPUT)


if __name__ == "__main__":
    main()
