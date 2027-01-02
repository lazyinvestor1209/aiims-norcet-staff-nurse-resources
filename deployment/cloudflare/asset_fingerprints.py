"""Content-addressed, same-origin browser assets for the Cloudflare artifact only."""
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ENTRIES = ("index.html", "exams.html", "master-series.html")
NAMESPACE = "_static"
# Reviewed root classic scripts / stylesheets. Relative module imports and vendor
# dependencies remain in their original directory (notably media.js/mermaid).
ALLOWED = frozenset([
  "ambient.css",
  "app.js",
  "brand.css",
  "card-feedback.css",
  "celebration.js",
  "collection-compact.css",
  "community-footer.css",
  "design-system.css",
  "exam-instructions.css",
  "exam-instructions.js",
  "exam-nursing-shell.js",
  "exam-registry.js",
  "exam-ssc-workspace.css",
  "exam-ssc-workspace.js",
  "exam-switcher.css",
  "exam-workspace.js",
  "learning-insights.css",
  "learning-insights.js",
  "master-entry.js",
  "master-json-paper.js",
  "master-series.css",
  "master-series.js",
  "practice-compact.css",
  "practice-schedule.css",
  "practice-schedule.js",
  "progress.js",
  "progress-dashboard.css",
  "quiz.js",
  "result-share.css",
  "result-share.js",
  "routine.js",
  "ssc-catalog.js",
  "ssc-reader.js",
  "railway-catalog.js",
  "railway-source.js",
  "railway-routes.js",
  "ssc-source-v2.js",
  "studio.css",
  "studio.js",
  "study-routes.js",
  "study-streak.css",
  "study-streak.js",
  "study-ui.js",
  "styles.css",
  "test-series-catalog.css",
  "test-series-catalog.js",
  "theme-presets.css",
  "theme-presets.js",
  "timing.js",
  "titles.js",
  "weekly-challenge.js"
])
UNMOVED = frozenset({"media.js"})
REF_ATTR = re.compile(r"""(?P<name>(?<=\s)(?:src|href)\s*=\s*)(?P<quote>["'])(?P<value>[^"']*)(?P=quote)""", re.I)
DIGEST = re.compile(r"[0-9a-f]{64}")
JS_RELATIVE = re.compile(r"""\bimport\s*\(|\bimport\s*["']|\bfrom\s*["']\.\.?/|\bdocument\.currentScript\b|\bimport\.meta\.url\b|\bimportScripts\s*\(""")
CSS_URL = re.compile(r"""url\(\s*["']?([^)'"]+)""",re.I)


def verify_movable(name, raw):
    text = raw.decode("utf-8")
    if name.endswith(".css"):
        if re.search(r"@import\b",text,re.I) or any(not item.strip().lower().startswith("data:") for item in CSS_URL.findall(text)):
            raise ValueError("Review stylesheet path-relative resources before fingerprinting: " + name)
    elif JS_RELATIVE.search(text):
        raise ValueError("Review script path-relative dependencies before fingerprinting: " + name)


class AssetTags(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.html = html
        self.lines = [0]
        for match in re.finditer("\n", html):
            self.lines.append(match.end())
        self.refs = []
        self.bases = []
        self.feed(html)
        self.close()

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "base":
            self.bases.append(attrs.get("href"))
        attr = "src" if tag == "script" else "href" if tag == "link" and attrs.get("rel", "").lower() == "stylesheet" else None
        if not attr or not attrs.get(attr):
            return
        if tag == "script" and attrs.get("type", "").lower() == "module" and Path(urlsplit(attrs[attr]).path).name in ALLOWED:
            raise ValueError("Review module path resolution before fingerprinting: " + attrs[attr])
        raw_tag = self.get_starttag_text()
        matches = [m for m in REF_ATTR.finditer(raw_tag) if m["name"].split("=")[0].strip().lower() == attr]
        if len(matches) != 1:
            raise ValueError("Review noncanonical asset declaration: " + raw_tag)
        ref = matches[0]
        line, column = self.getpos()
        offset = self.lines[line - 1] + column
        if self.html[offset:offset+len(raw_tag)] != raw_tag:
            raise ValueError("HTML parser source span mismatch")
        self.refs.append((offset+ref.start("value"), offset+ref.end("value"), ref["value"]))


def _candidate(ref, allowed):
    url = urlsplit(ref)
    if url.scheme or url.netloc or url.fragment:
        return None
    path = url.path.removeprefix("./").removeprefix("/")
    if path.startswith(NAMESPACE + "/"):
        parts = path.split("/")
        if len(parts) != 3 or not DIGEST.fullmatch(parts[1]) or parts[2] not in allowed or url.query:
            raise ValueError("Invalid generated asset URL: " + ref)
        return parts[2]
    if "/" in path or not path.endswith((".css", ".js")) or path in UNMOVED:
        return None
    if path not in allowed:
        raise ValueError("Review new root asset before changing its caching: " + path)
    if url.query:
        args = parse_qs(url.query, keep_blank_values=True)
        if set(args) != {"v"} or len(args["v"]) != 1 or not args["v"][0]:
            raise ValueError("Unexpected asset query: " + ref)
    return path


def native_ssc_entries(root):
    # The reviewed native generator has one explicit root, one mock catalogue,
    # and a chapter page per catalogued safe ID. No arbitrary nested HTML gets
    # the root-relative asset-rewriting contract.
    if not (root / "ssc").exists():
        return ()
    catalog = json.loads((root / "ssc-catalog.json").read_text(encoding="utf-8"))
    ids = [chapter["id"] for chapter in catalog["chapters"]]
    if catalog.get("schema") != 1 or catalog.get("exam") != "ssc" or len(set(ids)) != len(ids) or not all(
            re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", cid) for cid in ids):
        raise ValueError("Invalid SSC cache entry inventory")
    entries = ("ssc/index.html", "ssc/mock-tests/index.html",
               *(f"ssc/chapters/{cid}/index.html" for cid in sorted(ids)))
    mocks=catalog.get("mocks")
    if not isinstance(mocks,list):raise ValueError("Missing SSC mock inventory")
    paper_ids=set();series_ids=set()
    for mock in mocks:
        ident,profile=mock.get("id"),mock.get("profileId")
        if not isinstance(profile,str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",profile) or not isinstance(ident,str) or not (re.fullmatch(re.escape(profile)+r"-mock-[0-9]{2,3}",ident) or {"mts-2025-cbe-new-year-2027":"mts-2025-cbe","cpo-2026-paper1-new-year-2027":"cpo-2026-paper1"}.get(ident)==profile) or mock.get("seriesId")!=profile or ident in paper_ids:
            raise ValueError("Invalid SSC private mock identity")
        paper_ids.add(ident);series_ids.add(profile)
    if paper_ids & series_ids:raise ValueError("Overlapping SSC private route identity")
    entries+=("ssc/mock-tests/saved/index.html",)
    entries+=tuple(f"ssc/mock-tests/{i}/index.html" for i in sorted(series_ids|paper_ids))
    entries+=tuple(f"ssc/mock-tests/{i}/result/index.html" for i in sorted(paper_ids))
    actual = {path.relative_to(root).as_posix() for path in (root / "ssc").rglob("*.html")}
    if actual != set(entries):
        raise ValueError("Unexpected or missing SSC cache entry")
    for entry in entries:
        path = root / entry
        if not path.is_file() or path.is_symlink() or any(parent.is_symlink() for parent in path.parents if parent != root.parent):
            raise ValueError("Unsafe SSC cache entry: " + entry)
        # The shared asset references are intentionally rooted through this
        # exact depth-relative base on native SSC documents.
        html=path.read_text(encoding="utf-8")
        if entry.startswith("ssc/mock-tests/") and entry!="ssc/mock-tests/index.html" and '<meta name="robots" content="noindex, follow">' not in html:
            raise ValueError("SSC private mock route must remain noindex")
        if AssetTags(html).bases != ["../" * (len(Path(entry).parts)-1)]:
            raise ValueError("Unexpected SSC cache entry base: " + entry)
    return entries


def native_norcet_entries(root):
    if not (root/"norcet").exists():
        return ()
    series=json.loads((root/"study-metrics.json").read_text(encoding="utf-8"))["masterSeries"]
    ids=set()
    for row in series["records"]:
        profile=row["profile"]
        mains=profile=="norcet-mains-practice"
        if (mains and row.get("format")=="nursing-json-v1" and row.get("number") is None and row.get("paperId")=="norcet-mains-new-year-2027-special" and row.get("path")=="Mock-Tests/norcet-mains-new-year-2027-special-v1.json"):
            ident=row["paperId"]
        else:
            if not (mains or profile=="norcet-prelims-practice") or type(row["number"]) is not int or not 1<=row["number"]<=100:
                raise ValueError("Invalid NORCET cache paper identity")
            ident=("mock-" if mains else "prelims-mock-")+str(row["number"]).zfill(3)
        if ident in ids:raise ValueError("Duplicate NORCET cache paper identity")
        ids.add(ident)
    entries=("norcet/mock-tests/index.html",*(f"norcet/mock-tests/{ident}/index.html" for ident in sorted(ids)),*(f"norcet/mock-tests/{ident}/result/index.html" for ident in sorted(ids)))
    actual={p.relative_to(root).as_posix() for p in (root/"norcet").rglob("*.html")}
    if actual!=set(entries):raise ValueError("Unexpected NORCET native cache entries")
    for entry in entries:
        path=root/entry
        if not path.is_file() or path.is_symlink() or any(p.is_symlink() for p in path.parents if p!=root.parent):
            raise ValueError("Unsafe NORCET native cache entry")
        html=path.read_text(encoding="utf-8")
        if entry!="norcet/mock-tests/index.html" and '<meta name="robots" content="noindex, follow">' not in html:
            raise ValueError("NORCET private mock route must remain noindex")
        if AssetTags(html).bases!=["../"*(len(Path(entry).parts)-1)]:
            raise ValueError("Unexpected NORCET native cache entry base")
    return entries


def short_anatomy_mock_binding(route, source):
    match = re.fullmatch(r"/nursing/anatomy-and-physiology/mock-tests/mock-(0[1-5])/", route)
    return bool(match and source == f"Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-{match.group(1)}-120-v2.md")


def native_nursing_reader_entries(root):
    manifest=root/"native-nursing-study-routes.json"
    if not manifest.exists():
        return ()
    doc=json.loads(manifest.read_text(encoding="utf-8"))
    if doc.get("schema")!=1 or not isinstance(doc.get("routes"),dict) or len(doc["routes"])>4096:
        raise ValueError("Invalid Nursing reader cache inventory")
    entries=[]
    for route,source in sorted(doc["routes"].items()):
        if not isinstance(source,str) or not source.startswith("Chapters/") or not (re.fullmatch(r"/nursing/[a-z0-9-]+/study/[a-z0-9-]+/[a-z0-9-]+-[0-9a-f]{16}/",route) or short_anatomy_mock_binding(route, source)):
            raise ValueError("Invalid Nursing reader cache identity")
        entry=route.lstrip("/")+"index.html"
        path=root/entry
        if not path.is_file() or path.is_symlink() or any(p.is_symlink() for p in path.parents if p!=root.parent):
            raise ValueError("Unsafe Nursing reader cache entry")
        if AssetTags(path.read_text(encoding="utf-8")).bases!=["../"*(len(Path(entry).parts)-1)]:
            raise ValueError("Unexpected Nursing reader cache entry base")
        entries.append(entry)
    actual={p.relative_to(root).as_posix() for p in (root/"nursing").glob("*/study/*/*/index.html")}
    actual.update(p.relative_to(root).as_posix() for p in (root/"nursing").glob("*/mock-tests/*/index.html"))
    if actual!=set(entries):
        raise ValueError("Unexpected Nursing reader cache entries")
    return tuple(entries)


def native_nursing_chapter_entries(root):
    if not (root/"nursing").exists():
        return ()
    metrics=root/"study-metrics.json"
    if not metrics.is_file():
        return ()  # Non-production isolated asset fixtures.
    chapters=json.loads(metrics.read_text(encoding="utf-8")).get("chapters")
    if not chapters:
        return ()
    ids=[chapter["id"] for chapter in chapters]
    if len(ids)!=36 or len(set(ids))!=len(ids) or not all(re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*",ident) for ident in ids):
        raise ValueError("Invalid canonical Nursing chapter inventory")
    library=root/"nursing/index.html"
    if not library.is_file() or library.is_symlink() or any(p.is_symlink() for p in library.parents if p!=root.parent):
        raise ValueError("Unsafe or missing native Nursing library")
    library_text=library.read_text(encoding="utf-8")
    if AssetTags(library_text).bases!=["../"] or '<link rel="canonical" href="https://www.justmockai.com/nursing/">' not in library_text:
        raise ValueError("Invalid native Nursing library binding")
    alias=root/"study-directory.html"
    if not alias.is_file() or alias.is_symlink() or any(p.is_symlink() for p in alias.parents if p!=root.parent):
        raise ValueError("Unsafe or missing native Nursing library alias")
    alias_text=alias.read_text(encoding="utf-8")
    if AssetTags(alias_text).bases!=["./"] or 'id="legacy-library-route"' not in alias_text or '<link rel="canonical" href="https://www.justmockai.com/nursing/">' not in alias_text:
        raise ValueError("Invalid native Nursing library alias binding")
    entries=["nursing/index.html","study-directory.html"]
    for ident in ids:
        entry="nursing/"+ident.lower()+"/index.html"; path=root/entry
        if not path.is_file() or path.is_symlink() or any(p.is_symlink() for p in path.parents if p != root.parent):
            raise ValueError("Unsafe or missing canonical Nursing shell")
        text=path.read_text(encoding="utf-8")
        if AssetTags(text).bases!=["../../"] or '<meta name="nursing-native-source" content="Chapters/'+ident+'/README.md">' not in text:
            raise ValueError("Invalid canonical Nursing overview binding")
        entries.append(entry)
    return tuple(entries)


def native_private_progress_entries(root):
    all_entries=[]
    families={"nursing":("","mocks","practice","previous-year","theory","videos","other","all-resources"),"ssc":("","mocks","practice","previous-year")}
    for family,names in families.items():
        path=root/(family+"-progress")
        if not path.exists():
            continue
        source=root/("study-metrics.json" if family=="nursing" else "ssc-catalog.json")
        chapters=json.loads(source.read_text(encoding="utf-8")).get("chapters",[])
        ids=[c.get("id") for c in chapters]
        if not ids or len(ids)>100 or any(not isinstance(i,str) or len(i)>80 or not re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*",i) for i in ids):
            raise ValueError("Unexpected progress chapter inventory")
        slugs=[i.lower() for i in ids]
        if len(slugs)!=len(set(slugs)):
            raise ValueError("Duplicate progress chapter route")
        names=(*names,*("chapters/"+slug for slug in slugs))
        entries=tuple((path/slug/"index.html").relative_to(root).as_posix() for slug in names)
        actual={p.relative_to(root).as_posix() for p in path.rglob("*.html")}
        if set(entries)!=actual:
            raise ValueError("Unexpected private progress route inventory")
        for entry in entries:
            file=root/entry
            if file.is_symlink() or any(p.is_symlink() for p in file.parents) or not file.is_file():
                raise ValueError("Unsafe private progress route")
            text=file.read_text(encoding="utf-8")
            base="../"*(len(Path(entry).parts)-1)
            if AssetTags(text).bases!=[base] or '<meta name="robots" content="noindex, follow">' not in text:
                raise ValueError("Private progress must remain noindex")
        all_entries.extend(entries)
    return tuple(all_entries)


def native_railway_entries(root):
    if not (root / "railway").exists():
        return ()
    manifest=json.loads((root/"railway-manifest.json").read_text(encoding="utf-8"))
    ids=[m.get("id") for m in manifest["mocks"]]
    if manifest.get("exam")!="railway" or not ids or len(set(ids))!=len(ids) or not all(isinstance(i,str) and re.fullmatch(r"rrb-level1-cen09-2025-cbt-mock-(0[1-9]|[1-9][0-9])",i) for i in ids):
        raise ValueError("Invalid Railway cache entry inventory")
    entries=("railway/index.html","railway/mock-tests/index.html","railway/mock-tests/saved/index.html",*(f"railway/mock-tests/{i}/index.html" for i in sorted(ids)),*(f"railway/mock-tests/{i}/result/index.html" for i in sorted(ids)))
    actual={p.relative_to(root).as_posix() for p in (root/"railway").rglob("*.html")}
    if actual!=set(entries):raise ValueError("Unexpected Railway native entry")
    # Exactly the two reviewed substantive public guides may be indexable.
    # Every other native Railway entry retains the existing noindex boundary.
    from seo import Head
    public={"railway/index.html":"/railway/","railway/mock-tests/index.html":"/railway/mock-tests/"}
    for entry in entries:
        path=root/entry
        if not path.is_file() or path.is_symlink() or any(p.is_symlink() for p in path.parents if p!=root.parent):
            raise ValueError("Unsafe Railway native entry: "+entry)
        html=path.read_text(encoding="utf-8")
        head=Head();head.feed(html)
        canonical="https://www.justmockai.com"+public.get(entry,"/railway/mock-tests/")
        noindex="noindex" in head.meta.get("robots","").lower()
        if (AssetTags(html).bases!=["../"*(len(Path(entry).parts)-1)] or head.canonicals!=[canonical]
                or noindex!=(entry not in public)
                or (entry in public and (html.count('id="railway-native-guide"')!=1 or not head.h1))
                or (entry not in public and '<meta name="robots" content="noindex, follow">' not in html)):
            raise ValueError("Unsafe Railway native entry: "+entry)
    return entries

def fingerprint_assets(root, allowed=ALLOWED):
    root = Path(root)
    native = native_ssc_entries(root) + native_norcet_entries(root) + native_nursing_reader_entries(root) + native_nursing_chapter_entries(root) + native_private_progress_entries(root) + native_railway_entries(root)
    if native:
        allowed = allowed | {"public-study.css"}
    planned = {}
    rewritten = {}
    seen = set()
    cached = {}
    for entry in (*ENTRIES, *native):
        html = (root / entry).read_text(encoding="utf-8")
        replacements = []
        for start, end, ref in AssetTags(html).refs:
            name = _candidate(ref, allowed)
            if name is None:
                continue
            if name not in cached:
                source = root / name
                if not source.is_file() or source.is_symlink():
                    raise ValueError("Missing or unsafe eligible asset: " + name)
                raw = source.read_bytes()
                verify_movable(name, raw)
                relative = f"{NAMESPACE}/{hashlib.sha256(raw).hexdigest()}/{name}"
                planned[relative] = raw
                cached[name] = relative
            relative = cached[name]
            seen.add(name)
            if ref.startswith("./" + NAMESPACE + "/") and ref != "./" + relative:
                raise ValueError("Changed bytes in previously fingerprinted output; rebuild from clean package")
            replacements.append((start,end,"./"+relative))
        for start,end,new in reversed(replacements):
            html = html[:start] + new + html[end:]
        rewritten[entry] = html
    if seen != set(allowed):
        raise ValueError("Eligible assets differ from declared entry assets: " + str(sorted(set(allowed)-seen)))
    # Fail closed if any unexpected file or symlink already occupies the cache namespace.
    directory = root / NAMESPACE
    if directory.is_symlink():
        raise ValueError("Unsafe fingerprint namespace")
    if directory.exists():
        for path in directory.rglob("*"):
            rel = path.relative_to(root).as_posix()
            if path.is_symlink() or (path.is_file() and (rel not in planned or path.read_bytes()!=planned[rel])):
                raise ValueError("Unexpected existing fingerprint asset: " + rel)
    for relative, raw in sorted(planned.items()):
        dest = root / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
    for entry, html in rewritten.items():
        (root / entry).write_text(html, encoding="utf-8")
    return {relative: len(raw) for relative, raw in sorted(planned.items())}
