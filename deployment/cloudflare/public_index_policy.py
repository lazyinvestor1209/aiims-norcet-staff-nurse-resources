"""Fail-closed build guards for the public www primary and two retained aliases.

Cloudflare Pages allows at most 100 _headers rules. Named placeholders match
only one path segment (not '/'), unlike splats. The two generated chapter
namespaces are the only bounded patterns; their complete packaged file
inventory is checked below. A missing chapter returns the noindex 404 page.
https://developers.cloudflare.com/pages/configuration/headers/#match-a-path
"""
from pathlib import Path
import json
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from seo import Head
from library_alias import SCRIPT as LIBRARY_ALIAS_SCRIPT

PRIMARY_ORIGIN = "https://www.justmockai.com"
PUBLIC_ORIGINS = (PRIMARY_ORIGIN, "https://justmockai.com", "https://sarkaripe.pages.dev")
TOP_LEVEL = (
    "/", "/exams", "/about", "/editorial", "/privacy", "/terms", "/contact",
    "/disclaimer", "/nursing/", "/norcet/mock-tests/", "/robots.txt",
    "/sitemap.xml", "/ssc/", "/ssc/mock-tests/",
)
RAILWAY_PUBLIC_ROUTES = ("/railway/", "/railway/mock-tests/")
CHAPTER_PATTERNS = ("/nursing/:chapter/", "/ssc/chapters/:chapter/")
PUBLIC_PATTERNS = TOP_LEVEL + CHAPTER_PATTERNS
CHAPTER_ROUTE = re.compile(r"/(?:nursing|ssc/chapters)/[a-z0-9]+(?:-[a-z0-9]+)*/")
SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


def public_rule(url):
    """Offline representation of the exact-host header detach rules."""
    u = urlsplit(url)
    origin = f"{u.scheme}://{u.netloc}"
    if u.path in RAILWAY_PUBLIC_ROUTES:
        return PRIMARY_ORIGIN + u.path if origin == PRIMARY_ORIGIN else None
    if origin not in PUBLIC_ORIGINS:
        return None
    for path in PUBLIC_PATTERNS:
        if ":chapter" in path:
            # The documented Pages placeholder doesn't match the delimiter '/'.
            if re.fullmatch(re.escape(path).replace(":chapter", r"[^/]+"), u.path):
                return f"{u.scheme}://{u.netloc}{path}"
        elif u.path == path:
            return f"{u.scheme}://{u.netloc}{path}"
    return None


def verify_header_config(headers):
    """Reject unknown detach rules or new path wildcards, and retain noindex."""
    blocks = {}
    rule = None
    for line in headers.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            rule = line
            if rule in blocks:
                raise ValueError("Duplicate header rule: " + rule)
            blocks[rule] = []
        else:
            if rule is None:
                raise ValueError("Header directive without a rule")
            blocks[rule].append(line.strip())
        if len(line) > 2000:
            raise ValueError("Cloudflare header line exceeds limit")
    if len(blocks) > 100:
        raise ValueError("Cloudflare Pages supports at most 100 header rules")
    expected = {host + path for host in PUBLIC_ORIGINS for path in PUBLIC_PATTERNS} | {PRIMARY_ORIGIN + path for path in RAILWAY_PUBLIC_ROUTES}
    detached = {rule for rule, directives in blocks.items()
                if "! X-Robots-Tag" in directives}
    if detached != expected or any(blocks[rule] != ["! X-Robots-Tag"] for rule in expected):
        raise ValueError("Unexpected public-index header detach rule")
    if next(iter(blocks), "") != "/*" or blocks["/*"] != [
        "X-Content-Type-Options: nosniff",
        "Referrer-Policy: strict-origin-when-cross-origin",
        "Content-Security-Policy: frame-ancestors 'none'; object-src 'none'; base-uri 'self'",
        "X-Frame-Options: DENY",
        "Permissions-Policy: camera=(self), fullscreen=(self), microphone=(), geolocation=()",
        "X-Robots-Tag: noindex",
    ]:
        raise ValueError("Default noindex/security boundary is missing or changed")
    # Retain existing cache revalidation and noindex rules, no broad exceptions.
    private = {
        "/*", "/source-cache/*", "/nursing-canonical-cache/*", "/master-json-data/*", "/study-metrics.json", "/study-home-metrics.json", "/site-catalog.json", "/railway-manifest.json", "/railway-catalog.json",
        *(host + "/source-cache/*" for host in PUBLIC_ORIGINS),
        *(host + "/master-json-data/*" for host in PUBLIC_ORIGINS),
    }
    if set(blocks) != expected | private | {"/_static/*"}:
        raise ValueError("Unexpected header rule outside the reviewed public inventory")
    if blocks["/_static/*"] != ["Cache-Control: public, max-age=31536000, immutable"]:
        raise ValueError("Fingerprint cache rule must only set immutable caching")
    for rule in ("/source-cache/*", "/nursing-canonical-cache/*", "/master-json-data/*", "/study-metrics.json", "/study-home-metrics.json", "/site-catalog.json", "/railway-manifest.json", "/railway-catalog.json"):
        if blocks[rule] != ["Cache-Control: no-cache"]:
            raise ValueError("Missing existing cache revalidation rule")
    for host in PUBLIC_ORIGINS:
        if any(blocks[host + route] != ["X-Robots-Tag: noindex"] for route in ("/source-cache/*","/master-json-data/*")):
            raise ValueError("Missing explicit raw-source noindex rule")


def validate_public_index_policy(site):
    """Ensure bounded chapter pattern cannot expose generated non-public files."""
    site = Path(site)
    verify_header_config((site / "_headers").read_text(encoding="utf-8"))
    urls = [p.text for p in ET.parse(site / "sitemap.xml").iter(SITEMAP_NS + "loc")]
    if not urls or len(urls) != len(set(urls)):
        raise ValueError("Empty or duplicate canonical sitemap")
    routes = set()
    expected_chapters = set()
    for url in urls:
        if not url or urlsplit(url).netloc != urlsplit(PRIMARY_ORIGIN).netloc or not public_rule(url):
            raise ValueError("Unexpected canonical sitemap URL: " + str(url))
        u = urlsplit(url)
        if u.fragment or (u.path in ("/", "/exams") and u.query !=
                          ("exam=nursing" if u.path == "/" else "exam=all")) or (
                          u.path not in ("/", "/exams") and u.query):
            raise ValueError("Unexpected public sitemap query or fragment: " + url)
        if u.path in ("/robots.txt", "/sitemap.xml"):
            raise ValueError("Sitemap cannot list itself or robots.txt as study pages")
        if CHAPTER_ROUTE.fullmatch(u.path):
            expected_chapters.add(u.path.lstrip("/") + "index.html")
        elif u.path not in TOP_LEVEL + RAILWAY_PUBLIC_ROUTES:
            raise ValueError("Invalid native public chapter slug: " + u.path)
        routes.add(u.path)
    if set(TOP_LEVEL + RAILWAY_PUBLIC_ROUTES) - {"/robots.txt", "/sitemap.xml"} != routes - {
            "/" + p.removesuffix("index.html") for p in expected_chapters}:
        raise ValueError("Missing exact native/top-level public sitemap routes")
    actual_chapters = set()
    for prefix in ("nursing", "ssc/chapters"):
        path = site / prefix
        if not path.is_dir():
            raise ValueError("Missing generated chapter namespace: " + prefix)
        actual_chapters.update(p.relative_to(site).as_posix()
                               for p in path.rglob("*") if p.is_file())
    # Library is a separate exact public top-level route, not a chapter.
    library_path="nursing/index.html"
    if library_path not in actual_chapters:
        raise ValueError("Native Nursing library missing")
    library_head=Head();library_head.feed((site/library_path).read_text(encoding="utf-8"))
    if library_head.canonicals != [PRIMARY_ORIGIN+"/nursing/"] or "noindex" in library_head.meta.get("robots","").lower():
        raise ValueError("Native Nursing library must be clearly canonical and indexable")
    actual_chapters.remove(library_path)
    alias=site/"study-directory.html"
    alias_html=alias.read_text(encoding="utf-8")
    alias_head=Head();alias_head.feed(alias_html)
    if alias_head.canonicals != [PRIMARY_ORIGIN+"/nursing/"] or "noindex" not in alias_head.meta.get("robots","").lower() or alias_html.count(LIBRARY_ALIAS_SCRIPT)!=1 or any(public_rule(host+path) for host in PUBLIC_ORIGINS for path in ("/study-directory","/study-directory.html")):
        raise ValueError("Legacy directory must remain a noindex native library alias")
    native_manifest=site/'native-nursing-study-routes.json'
    if native_manifest.exists():
        manifest=json.loads(native_manifest.read_text(encoding='utf-8'))
        if manifest.get('schema')!=1 or not isinstance(manifest.get('routes'),dict):
            raise ValueError('Invalid native reader inventory')
        for route,source in manifest['routes'].items():
            short = re.fullmatch(r'/nursing/anatomy-and-physiology/mock-tests/mock-(0[1-5])/', route)
            short_binding = bool(short and source == f"Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-{short.group(1)}-120-v2.md")
            if not isinstance(source,str) or not source.startswith('Chapters/') or not (re.fullmatch(r'/nursing/[a-z0-9-]+/study/[a-z0-9-]+/[a-z0-9-]+-[0-9a-f]{16}/',route) or short_binding):
                raise ValueError('Invalid native reader identity')
            path=site/(route.lstrip('/')+'index.html'); head=Head();head.feed(path.read_text(encoding='utf-8'))
            chapter=route.split('/')[2]; guide='/nursing/'+chapter+'/'
            canonical=PRIMARY_ORIGIN+(guide if guide.lstrip('/')+'index.html' in expected_chapters else '/nursing/')
            if head.canonicals!=[canonical] or 'noindex' not in head.meta.get('robots','').lower() or head.meta.get('nursing-native-source')!=source or any(public_rule(host+route) for host in PUBLIC_ORIGINS):
                raise ValueError('Native reader must remain bound and noindex: '+route)
            packaged=path.relative_to(site).as_posix()
            if packaged not in actual_chapters: raise ValueError('Native reader missing from package inventory')
            actual_chapters.remove(packaged)
    if actual_chapters != expected_chapters:
        raise ValueError("Packaged chapter inventory differs from public sitemap")
    for p in expected_chapters:
        head = Head()
        head.feed((site / p).read_text(encoding="utf-8"))
        if head.canonicals != [PRIMARY_ORIGIN + "/" + p.removesuffix("index.html")] or (
                "noindex" in head.meta.get("robots", "").lower()):
            raise ValueError("Unexpected generated chapter canonical: " + p)
    # Stable paper launches are intentionally private-to-indexing aliases.
    # Only the genuine shared catalog is a public canonical page.
    mock_dir=site/"norcet"/"mock-tests"
    if mock_dir.exists():
        series=json.loads((site/"study-metrics.json").read_text(encoding="utf-8"))["masterSeries"]
        expected={"index.html"}
        for row in series["records"]:
            mains=row["profile"]=="norcet-mains-practice"
            if (mains and row.get("format")=="nursing-json-v1" and row.get("number") is None and row.get("paperId")=="norcet-mains-new-year-2027-special" and row.get("path")=="Mock-Tests/norcet-mains-new-year-2027-special-v1.json"):
                entry=row["paperId"]+"/index.html"
            else:
                if not (mains or row["profile"]=="norcet-prelims-practice") or type(row["number"]) is not int or not 1<=row["number"]<=100:
                    raise ValueError("Invalid NORCET launch identity")
                entry=("mock-" if mains else "prelims-mock-")+str(row["number"]).zfill(3)+"/index.html"
            if entry in expected:raise ValueError("Duplicate NORCET launch identity")
            expected.add(entry)
            expected.add(entry.removesuffix('index.html')+'result/index.html')
        actual={p.relative_to(mock_dir).as_posix() for p in mock_dir.rglob("*") if p.is_file()}
        if actual!=expected:raise ValueError("Packaged NORCET launch inventory differs from active mocks")
        for entry in sorted(expected-{"index.html"}):
            path=mock_dir/entry
            head=Head();head.feed(path.read_text(encoding="utf-8"))
            route="/norcet/mock-tests/"+entry.removesuffix("index.html")
            if head.canonicals!=[PRIMARY_ORIGIN+"/norcet/mock-tests/"] or "noindex" not in head.meta.get("robots","").lower() or any(public_rule(host+route) for host in PUBLIC_ORIGINS):
                raise ValueError("NORCET launch alias must remain noindex: "+entry)
    ssc_dir=site/"ssc"/"mock-tests"
    if ssc_dir.exists():
        catalog=json.loads((site/"ssc-catalog.json").read_text(encoding="utf-8"))
        papers={};profiles=set()
        for mock in catalog["mocks"]:
            ident,profile=mock.get("id"),mock.get("profileId")
            if not isinstance(profile,str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",profile) or not isinstance(ident,str) or not (re.fullmatch(re.escape(profile)+r"-mock-[0-9]{2,3}",ident) or {"mts-2025-cbe-new-year-2027":"mts-2025-cbe","cpo-2026-paper1-new-year-2027":"cpo-2026-paper1"}.get(ident)==profile) or mock.get("seriesId")!=profile or ident in papers:
                raise ValueError("Invalid SSC private mock identity")
            papers[ident]=profile;profiles.add(profile)
        if set(papers)&profiles:raise ValueError("Duplicate SSC private identity")
        expected={"index.html","saved/index.html",*(i+"/index.html" for i in set(papers)|profiles),*(i+"/result/index.html" for i in papers)}
        actual={p.relative_to(ssc_dir).as_posix() for p in ssc_dir.rglob("*") if p.is_file()}
        if actual!=expected:raise ValueError("Packaged SSC private mock routes differ from published inventory")
        for entry in expected-{"index.html"}:
            head=Head();head.feed((ssc_dir/entry).read_text(encoding="utf-8"))
            route="/ssc/mock-tests/"+entry.removesuffix("index.html")
            if head.canonicals!=[PRIMARY_ORIGIN+"/ssc/mock-tests/"] or "noindex" not in head.meta.get("robots","").lower() or any(public_rule(host+route) for host in PUBLIC_ORIGINS):
                raise ValueError("SSC private mock route must remain noindex: "+entry)
    railway_dir=site/"railway"
    if not railway_dir.is_dir():
        raise ValueError("Missing public Railway guides")
    if railway_dir.exists():
        manifest=json.loads((site/"railway-manifest.json").read_text(encoding="utf-8"))
        ids=[m.get("id") for m in manifest["mocks"]]
        if manifest.get("exam")!="railway" or not ids or len(set(ids))!=len(ids) or not all(isinstance(i,str) and re.fullmatch(r"rrb-level1-cen09-2025-cbt-mock-(0[1-9]|[1-9][0-9])",i) for i in ids):
            raise ValueError("Invalid Railway private identity")
        expected={"index.html","mock-tests/index.html","mock-tests/saved/index.html",*(f"mock-tests/{i}/index.html" for i in ids),*(f"mock-tests/{i}/result/index.html" for i in ids)}
        actual={x.relative_to(railway_dir).as_posix() for x in railway_dir.rglob("*") if x.is_file()}
        if actual!=expected:raise ValueError("Railway private route inventory mismatch")
        for entry in expected:
            html=(railway_dir/entry).read_text(encoding="utf-8")
            head=Head();head.feed(html)
            route="/railway/"+entry.removesuffix("index.html")
            canonical=PRIMARY_ORIGIN+("/railway/" if entry=="index.html" else "/railway/mock-tests/")
            noindex = "noindex" in head.meta.get("robots","").lower()
            if route in RAILWAY_PUBLIC_ROUTES:
                if (head.canonicals != [PRIMARY_ORIGIN + route] or noindex
                        or public_rule(PRIMARY_ORIGIN + route) != PRIMARY_ORIGIN + route
                        or any(public_rule(host + route) for host in PUBLIC_ORIGINS if host != PRIMARY_ORIGIN)
                        or html.count('id="railway-native-guide"') != 1 or not head.h1):
                    raise ValueError("Railway public guide is not canonical/indexable: "+entry)
            elif head.canonicals!=[canonical] or not noindex or any(public_rule(host+route) for host in PUBLIC_ORIGINS):
                raise ValueError("Railway route must remain private to indexing: "+entry)
            match=re.fullmatch(r"mock-tests/(rrb-level1-cen09-2025-cbt-mock-[0-9]{2})/(?:result/)?index.html",entry)
            if match and head.meta.get("railway-native-paper")!=match[1]:raise ValueError("Railway paper identity mismatch")
    robots = (site / "robots.txt").read_text(encoding="utf-8")
    if [line.strip() for line in robots.splitlines() if line.lower().startswith("sitemap:")] != [
            "Sitemap: " + PRIMARY_ORIGIN + "/sitemap.xml"]:
        raise ValueError("robots.txt must name only the www sitemap")
    not_found = Head()
    not_found.feed((site / "404.html").read_text(encoding="utf-8"))
    if "noindex" not in not_found.meta.get("robots", "").lower():
        raise ValueError("Missing route 404 must remain noindex")
