#!/usr/bin/env python3
"""Generate noindex native Nursing reader aliases from the exact published source catalog.

The shared reader resolves the inline source binding; generation is integrated
only after canonical chapter landings. No source/score/history
identity is changed. No new routes are added to the public sitemap.
"""
import html
import json
import re
import unicodedata
from pathlib import Path, PurePosixPath

PREFIX = "Chapters/"
ORIGIN = "https://www.justmockai.com"
MAX_NATIVE_ROUTES = 4096
ROUTE = re.compile(r"/nursing/[a-z0-9-]+/study/[a-z0-9-]+/[a-z0-9-]+-[0-9a-f]{16}/")
MANIFEST = "native-nursing-study-routes.json"
# Exact public active bank aliases; neither filename parsing nor a newer
# source automatically changes which bank owns the readable route.
SHORT_MOCK_ROUTES = {
    "Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-01-120-v2.md": "/nursing/anatomy-and-physiology/mock-tests/mock-01/",
    "Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-02-120-v2.md": "/nursing/anatomy-and-physiology/mock-tests/mock-02/",
    "Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-03-120-v2.md": "/nursing/anatomy-and-physiology/mock-tests/mock-03/",
    "Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-04-120-v2.md": "/nursing/anatomy-and-physiology/mock-tests/mock-04/",
    "Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-05-120-v2.md": "/nursing/anatomy-and-physiology/mock-tests/mock-05/"
}


def preferred_path(source):
    return SHORT_MOCK_ROUTES.get(source) or native_path(source)


def exact_native_binding(route, source):
    return native_path(source) == route or SHORT_MOCK_ROUTES.get(source) == route


def valid_source(path):
    if not isinstance(path, str) or not path.startswith(PREFIX) or re.search(r"[?#%\\\x00-\x1f\x7f]", path):
        return False
    parts = path.split("/")
    if any(part in (".", "..") or not part and i != len(parts)-1 for i, part in enumerate(parts)):
        return False
    return path.endswith("/") or path.endswith(".md") and parts[-1][:-3] not in ("", ".", "..")


def slug(value):
    normalized = unicodedata.normalize("NFKD", value).lower()
    normalized = re.sub(r"[\u0300-\u036f]", "", normalized)
    return re.sub(r"[^a-z0-9]+", "-", normalized).strip("-")[:72].rstrip("-") or "study"


def route_hash(path):
    value = 14695981039346656037
    for byte in path.encode("utf-8"):
        value = ((value ^ byte) * 1099511628211) & ((1 << 64)-1)
    return f"{value:016x}"


def native_path(path):
    if not valid_source(path):
        raise ValueError("Invalid exact Nursing source identity")
    folder = path.endswith("/")
    relative = path[len(PREFIX):].removesuffix("/")
    parts = relative.split("/") if relative else []
    chapter = parts.pop(0) if parts else "all-chapters"
    category = parts[0] if len(parts)>1 else "folders" if folder else "overview"
    leaf = (parts[-1] if parts else chapter).removesuffix(".md")
    route = f"/nursing/{slug(chapter)}/study/{slug(category)}/{slug(leaf)}-{route_hash(path)}/"
    if not ROUTE.fullmatch(route):
        raise ValueError("Unsafe native route")
    return route


def plan_routes(site, catalog, held=()):
    site = Path(site)
    directories = catalog["directories"]
    sources = {PREFIX}
    for name, entries in directories.items():
        if name == "Chapters" or name.startswith(PREFIX):
            sources.add(name.rstrip("/")+"/")
        for entry in entries:
            path = entry["path"]
            if not path.startswith(PREFIX):
                continue
            if entry["type"] == "dir":
                sources.add(path.rstrip("/")+"/")
            elif entry["type"] == "file" and path.endswith(".md"):
                sources.add(path)
    expected = {p.relative_to(site/"source-cache").as_posix()
                for p in (site/"source-cache"/"Chapters").rglob("*.md") if p.is_file()}
    if {path for path in sources if not path.endswith("/")} != expected:
        raise ValueError("Published catalog and exact Markdown snapshot diverge")
    if any(path in held for path in sources) or len(sources) > MAX_NATIVE_ROUTES:
        raise ValueError("Held source or native route budget exceeded")
    result = {}
    for path in sorted(sources):
        route = native_path(path)
        if route in result:
            raise ValueError("Native path identity collision")
        if not path.endswith("/"):
            source = site/"source-cache"/path
            if source.is_symlink() or not source.is_file():
                raise ValueError("Unpublished or unsafe native source")
        result[route] = path
    # Only exact already-published active chapter mock records receive a
    # short alias. Archived v1 banks retain their original identity/routes.
    selected = set(SHORT_MOCK_ROUTES) & sources
    if selected:
        metrics = json.loads((site/"study-metrics.json").read_text(encoding="utf-8"))
        records = [r for c in metrics["chapters"] if c["id"] == "Anatomy-and-Physiology" for r in c["records"]]
        active = {r["path"] for r in records if r["category"] == "mock" and r["slots"] == 120
                  and (meta := metrics["resources"].get(r["path"], {})).get("type") == "Mock test"
                  and not meta.get("historical") and not meta.get("draft")}
        for source in sorted(selected):
            route = SHORT_MOCK_ROUTES[source]
            if source not in active or route in result:
                raise ValueError("Short mock route is not an exact active bank or collides")
            result[route] = source
    if len(result) > MAX_NATIVE_ROUTES:
        raise ValueError("Native route budget exceeded")
    return result


def route_target(site, route):
    if not ROUTE.fullmatch(route) and route not in SHORT_MOCK_ROUTES.values():
        raise ValueError("Invalid native reader destination")
    out = site.joinpath(*PurePosixPath(route.strip("/")).parts)/"index.html"
    if any(path.is_symlink() for path in (out, *out.parents) if path.is_relative_to(site)):
        raise ValueError("Symlink in native reader destination")
    return out


def render_shell(shell, route, source, canonical):
    if not exact_native_binding(route, source) or not canonical.startswith(ORIGIN+"/"):
        raise ValueError("Unbound native reader source")
    if shell.count("<head>") != 1 or "<base " in shell or '<meta name="nursing-native-source"' in shell or 'rel="canonical"' in shell:
        raise ValueError("Unexpected shared Nursing shell")
    # Do not activate an inert copy of a shell that cannot resolve its own
    # native source. The emitter/reader integration has its own review gate.
    if "study-routes.js" not in shell or "SarkariPeStudyRoutes" not in shell:
        raise ValueError("Shared Nursing shell does not support native study routes yet")
    depth = len(PurePosixPath(route.strip("/")).parts)
    head = (f'<head><base href="{ "../"*depth }">'
            f'<meta name="nursing-native-source" content="{html.escape(source, quote=True)}">'
            '<meta name="robots" content="noindex, follow">'
            f'<link rel="canonical" href="{html.escape(canonical, quote=True)}">')
    text = shell.replace("<head>", head, 1)
    text = text.replace('href="#main"', f'href=".{route}#main"', 1)
    # No-JS and failed bootstrap should never resemble another chapter.
    text = text.replace('<main id="main">', '<main id="main"><noscript><p>Enable JavaScript to open this study resource. <a href="'+html.escape(canonical, quote=True)+'">Browse the chapter guide</a>.</p></noscript>', 1)
    return text


def build(site, held_path):
    site = Path(site).resolve()
    catalog = json.loads((site/"site-catalog.json").read_text(encoding="utf-8"))
    held = {entry["path"] for entry in json.loads(Path(held_path).read_text(encoding="utf-8"))["entries"]}
    routes = plan_routes(site, catalog, held)
    shell = (site/"index.html").read_text(encoding="utf-8")
    rendered = {}
    for route, source in routes.items():
        chapter = route.split("/")[2]
        # Archived/evidence files stay noindex; only substantive,
        # existing canonical chapter guides or the directory receive authority.
        target = site/"nursing"/chapter/"index.html"
        canonical = ORIGIN+"/nursing/"+chapter+"/" if target.is_file() else ORIGIN+"/nursing/"
        path = route_target(site, route)
        if path.exists() and f'<meta name="nursing-native-source" content="{html.escape(source, quote=True)}">' not in path.read_text(encoding="utf-8"):
            raise ValueError("Refusing to overwrite non-native public page")
        rendered[path] = render_shell(shell, route, source, canonical)
    # If a formerly published source is removed/held, never leave a route
    # behind. Delete only the exact previous manifest-owned HTML alias.
    manifest = site/MANIFEST
    if manifest.exists():
        previous = json.loads(manifest.read_text(encoding="utf-8"))
        if previous.get("schema") != 1 or not isinstance(previous.get("routes"), dict):
            raise ValueError("Invalid previous native route manifest")
        for route, source in previous["routes"].items():
            if not exact_native_binding(route, source):
                raise ValueError("Unexpected previous native path identity")
            if route in routes:
                continue
            path = route_target(site, route)
            if path.exists():
                if f'<meta name="nursing-native-source" content="{html.escape(source, quote=True)}">' not in path.read_text(encoding="utf-8"):
                    raise ValueError("Refusing to remove non-native public page")
                path.unlink()
    for path, content in rendered.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    manifest.write_text(json.dumps({"schema":1,"routes":routes},ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    print(f"Native Nursing reader aliases: {len(routes)} exact noindex routes; sitemap unchanged")


if __name__ == "__main__":
    HERE = Path(__file__).resolve().parent
    build(HERE, HERE.parent/"deployment/publication-holds.json")
