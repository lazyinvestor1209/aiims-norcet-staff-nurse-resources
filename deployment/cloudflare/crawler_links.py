"""Make Cloudflare's static crawler-facing navigation independent of <base>.

Keep base tags for the shared runtime and leave scripts, resources, external
links, fragments, private routing and browser storage unchanged.
"""
from html import escape, unescape
from html.parser import HTMLParser
import re
from urllib.parse import urljoin, urlsplit, urlunsplit

ORIGIN = "https://www.justmockai.com"
LIMIT = 69

def short_title(title):
    """Preserve the actual subject and brand, removing only verbose suffixes."""
    if len(title) <= LIMIT:
        return title
    options = [
        title.replace("Nursing Chapter Library | Free NORCET & Staff Nurse Practice", "Nursing Chapter Library | NORCET & Staff Nurse"),
        title.replace(" | Nursing MCQs & Revision |", " | Nursing MCQs |"),
        title.replace(" | SSC Practice MCQs & Revision |", " | SSC MCQs |"),
        title.replace(" | Nursing MCQs & Revision |", " | Nursing |"),
        title.replace(" | SSC Practice MCQs & Revision |", " | SSC |"),
    ]
    if title.endswith(" | JustMockAI") and title.count(" | ") > 1:
        options.append(title.split(" | ", 1)[0] + " | JustMockAI")
    return next((s for s in options if len(s) <= LIMIT), title)

class StaticLinks(HTMLParser):
    def __init__(self, text, route):
        super().__init__(convert_charrefs=True)
        self.text = text
        self.page = ORIGIN + route
        self.base = None
        self.anchors = []
        self.offsets = [0]
        self.offsets.extend(m.end() for m in re.finditer("\\n", text))
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "base" and self.base is None and attrs.get("href"):
            self.base = urljoin(self.page, attrs["href"])
        if tag in ("a", "area") and attrs.get("href"):
            line, col = self.getpos()
            raw = self.get_starttag_text()
            self.anchors.append((self.offsets[line-1]+col, raw, attrs["href"]))

    def rewrite(self):
        if (self.base is None or urlsplit(self.base).netloc != urlsplit(ORIGIN).netloc
                or urlsplit(self.page).path.count("/") < 2):
            return self.text
        text = self.text
        for pos, raw, href in reversed(self.anchors):
            u = urlsplit(href)
            if u.scheme or u.netloc or href.startswith(("/", "#")):
                continue
            dest = urlsplit(urljoin(self.base, href))
            if dest.netloc != urlsplit(ORIGIN).netloc:
                continue
            replacement = urlunsplit(("", "", dest.path, dest.query, dest.fragment))
            if href == "./" and 'id="home-link"' in self.text and ('id="home-link"' in raw or 'class="brand"' in raw):
                replacement = "/?exam=nursing"
            # Preserve all other attributes and every byte outside this tag.
            attr = re.compile(r"""(\s+href\s*=\s*)(["'])(.*?)\2""", re.I | re.S)
            updated, n = attr.subn(lambda m: m[1]+m[2]+escape(replacement, quote=True)+m[2], raw, count=1)
            if n != 1:
                raise ValueError("Expected quoted navigation href: " + raw[:120])
            text = text[:pos] + updated + text[pos+len(raw):]
        return text

WORKSPACE_HEADINGS = re.compile(r'<h1(?P<attrs>[^>]*)>(?P<label>.*?)</h1>', re.S | re.I)

def single_workspace_heading(text):
    """Only the seven Nursing shell headings: hidden panels are subordinate
    until the runtime promotes the heading of the panel the learner opens."""
    headings = list(WORKSPACE_HEADINGS.finditer(text))
    if 'id="home"' not in text or 'id="reader-title"' not in text or len(headings) != 7:
        return text
    initial = 4 if '<section id="progress-page">' in text else 0
    for i, m in reversed(list(enumerate(headings))):
        tag = "h1" if i == initial else "h2"
        repl = f'<{tag}{m["attrs"]} data-workspace-page-heading>{m["label"]}</{tag}>'
        text = text[:m.start()] + repl + text[m.end():]
    return text

def route_for(path, site):
    relative = path.relative_to(site).as_posix()
    if relative == "index.html":
        return "/"
    if relative.endswith("/index.html"):
        return "/" + relative[:-len("index.html")]
    return "/" + relative

def known_redirects(site):
    """Only historical malformed URL families in Bing's report; no catch-all."""
    rules = {}
    for parent in ("nursing", "norcet/mock-tests"):
        root = "/" + parent + "/"
        candidates = ["/nursing/", "/norcet/mock-tests/"]
        for name in ("about", "editorial", "privacy", "terms", "contact", "disclaimer"):
            if (site / (name + ".html")).is_file():
                rules[root + name + ".html"] = "/" + name
                rules[root + name] = "/" + name
        family = site / parent
        if family.is_dir():
            candidates.extend(route_for(p, site) for p in family.glob("*/index.html"))
        for dest in candidates:
            if (site / dest.lstrip("/") / "index.html").is_file():
                wrong = root + dest.lstrip("/")
                if not (site / wrong.lstrip("/") / "index.html").is_file():
                    rules[wrong] = dest
                    rules[wrong.rstrip("/")] = dest
    return rules

def validate_redirect_file(site):
    """Fail the release if the actual artifact cannot be parsed by Pages."""
    expected = known_redirects(site)
    path = site / "_redirects"
    if not expected:
        if path.exists():
            raise ValueError("Unexpected redirect artifact")
        return
    if not path.is_file():
        raise ValueError("Missing redirect artifact")
    raw = path.read_bytes()
    if not raw.endswith(b"\n") or b"\\n" in raw or b"\r" in raw:
        raise ValueError("Redirect artifact must use real LF-separated lines")
    parsed = {}
    for line in raw.decode("utf-8").splitlines():
        fields = line.split()
        if len(fields) != 3 or fields[2] != "301" or len(line) > 1000:
            raise ValueError("Invalid static redirect rule")
        source, dest, _ = fields
        if source in parsed or source == dest or "*" in source:
            raise ValueError("Duplicate, recursive or wildcard redirect rule")
        if not source.startswith("/") or not dest.startswith("/") or dest.startswith("//"):
            raise ValueError("Redirect must use local root-relative paths")
        parsed[source] = dest
    if parsed != expected:
        raise ValueError("Redirect artifact does not match exact legacy inventory")


def repair_crawler_pages(site):
    changed = 0
    for path in sorted(site.rglob("*.html")):
        original = path.read_text(encoding="utf-8")
        text = StaticLinks(original, route_for(path, site)).rewrite()
        text = re.sub(r"<title>(.*?)</title>", lambda m:
                      "<title>" + escape(short_title(unescape(m[1]))) + "</title>"
                      if len(unescape(m[1])) > LIMIT else m[0], text, count=1, flags=re.S)
        text = single_workspace_heading(text)
        if text != original:
            path.write_text(text, encoding="utf-8")
            changed += 1
    rules = known_redirects(site)
    if len(rules) > 2000 or (site / "_redirects").exists():
        raise ValueError("Unexpected redirect inventory")
    if rules:
        lines = [f"{src} {dest} 301" for src, dest in sorted(rules.items())]
        (site / "_redirects").write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    validate_redirect_file(site)
    print(f"Crawler navigation repaired in {changed} HTML files; {len(rules)} exact legacy redirects.")
