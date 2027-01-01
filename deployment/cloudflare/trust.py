"""Apply trust navigation to full HTML in the final public Cloudflare artifact."""
import re

NOTICE = 'Not affiliated with any government agency. Verify exam details on official government websites.'
LINK = '<a href="/disclaimer">Disclaimer</a>'
MARKER = 'data-sarkaripe-trust="1"'
FOOTER = re.compile(r'<footer\b[^>]*>.*?</footer>', re.I | re.S)
POLICY_NAV = re.compile(r'(<nav\b[^>]*class="[^"]*site-policy-links[^"]*"[^>]*>)(.*?)(</nav>)', re.I | re.S)


def add_trust_footer(html):
    if MARKER in html:
        return html

    def update(match):
        footer = match.group(0)
        if NOTICE not in footer:
            brand = re.search(r'(<span\b[^>]*class="footer-brand-line"[^>]*>.*?)(</span>\s*(?:<nav|</footer>))', footer, re.S)
            if brand:
                footer = footer[:brand.end(1)] + ' · ' + NOTICE + footer[brand.end(1):]
            else:
                footer = re.sub(r'(<footer\b[^>]*>)', r'\1<span class="footer-brand-line">' + NOTICE + '</span>', footer, count=1)
        if not re.search(r'href="(?:[^"]*/)?disclaimer(?:\.html)?"', footer):
            if POLICY_NAV.search(footer):
                footer = POLICY_NAV.sub(lambda m: m[1] + m[2] + LINK + m[3], footer, count=1)
            else:
                footer = footer.replace('</footer>', '<nav class="site-policy-links" aria-label="Site information">' + LINK + '</nav></footer>', 1)
        return re.sub(r'<footer\b', '<footer ' + MARKER, footer, count=1)

    if FOOTER.search(html):
        return FOOTER.sub(update, html, count=1)
    footer = ('<footer class="policy-footer sarkaripe-footer" ' + MARKER + '><span class="footer-brand-line">' + NOTICE +
              '</span><nav class="site-policy-links" aria-label="Site information"><a href="/about">About</a>'
              '<a href="/editorial">Editorial policy</a><a href="/privacy">Privacy</a><a href="/terms">Terms</a>'
              '<a href="/contact">Contact</a>' + LINK + '</nav></footer>')
    if '</body>' not in html:
        raise ValueError("Expected HTML body for trust footer")
    return html.replace('</body>', footer + '</body>', 1)


def apply_trust_footers(site):
    paths = list(site.glob('*.html'))
    for folder in ('nursing', 'norcet', 'ssc', 'nursing-progress', 'ssc-progress', 'railway'):
        paths.extend((site / folder).rglob('index.html'))
    for path in paths:
        html = path.read_text(encoding='utf-8')
        path.write_text(add_trust_footer(html), encoding='utf-8')
    print(f"Verified trust footer on {len(paths)} HTML documents.")
