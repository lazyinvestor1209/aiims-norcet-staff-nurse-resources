"""Cloudflare-only, exact legacy-host move notice. No cross-origin state transfer."""
from pathlib import Path
import re

TOP_LEVEL = frozenset((
    "index.html", "exams.html", "master-series.html", "weekly-competition.html",
    "study-backup.html", "study-directory.html", "nursing/index.html", "about.html", "contact.html",
    "editorial.html", "privacy.html", "terms.html", "disclaimer.html", "404.html",
    "nursing-progress/index.html","ssc-progress/index.html",
    *("ssc-progress/"+slug+"/index.html" for slug in ("mocks","practice","previous-year")),
    *("nursing-progress/"+slug+"/index.html" for slug in ("mocks","practice","previous-year","theory","videos","other","all-resources")),
))
# Only packaged, already validated learner HTML, never raw source/cache, reports,
# arbitrary files or previews. Future generated Nursing aliases use this pattern.
NATIVE = re.compile(r"(?:ssc/(?:index\.html|mock-tests/(?:index\.html|[a-z0-9-]+/(?:result/)?index\.html)|chapters/[a-z0-9-]+/index\.html)|nursing/[a-z0-9-]+/(?:index\.html|study/[a-z0-9-]+/[a-z0-9-]+-[0-9a-f]{16}/index\.html)|norcet/mock-tests/(?:index\.html|(?:prelims-)?mock-[0-9]{3}/(?:result/)?index\.html)|(?:nursing|ssc)-progress/chapters/[a-z0-9]+(?:-[a-z0-9]+)*/index\.html)")
SCRIPT = r"""<script id="legacy-site-move-script">
(function () {
  'use strict';
  // Do not inspect history, query, private browser state or send requests.
  if(location.origin!=='https://sarkaripe.pages.dev')return;
  function mount(){
    if(!document.body||document.getElementById('legacy-site-move'))return;
    const style=document.createElement('style');
    style.textContent=`
body > #legacy-site-move {
  box-sizing:border-box;display:flex;flex-wrap:wrap;align-items:center;
  justify-content:center;gap:2px 14px;padding:8px 12px;margin:0;min-width:0;
  color:#fff;background:#8b1d2b;border-bottom:1px solid #681320;
  font:600 13px/1.4 system-ui,sans-serif;overflow-wrap:anywhere;
}
html.studio-react body > #legacy-site-move {margin-inline-start:var(--effective-rail,0px)}
#legacy-site-move > p {margin:0;color:inherit;min-width:0}
#legacy-site-move .legacy-site-actions {display:flex;align-items:center;flex-wrap:wrap;gap:2px 14px;min-width:0}
#legacy-site-move a {display:inline-flex;align-items:center;color:#fff;font:inherit;text-decoration:underline;text-underline-offset:3px;min-height:32px}
#legacy-site-move a:focus-visible {outline:2px solid #fff;outline-offset:2px;border-radius:3px}
@media(max-width:700px){
  html.studio-react body > #legacy-site-move {margin-inline-start:0}
  body > #legacy-site-move {justify-content:start;gap:0 12px}
  #legacy-site-move a {min-height:44px}
}
body[data-mock-session="active"] > #legacy-site-move,
body[data-mock-focus="true"] > #legacy-site-move,
body[data-master-screen="exam"] > #legacy-site-move,
body.focus-study > #legacy-site-move,
body:has(#reader:not([hidden]) :is(.quiz-panel,#practice)[data-view="practice"]) > #legacy-site-move,
body:has(#exam-main #ssc-question-reader.ssc-practice-reader:not([hidden]) .ssc-practice-options) > #legacy-site-move,
body:has(#weekly-exam:not([hidden])) > #legacy-site-move { display:none !important }
`;
    document.head.append(style);
    const banner=document.createElement('aside');
    banner.id='legacy-site-move';banner.setAttribute('aria-label','Important website address update');
    const notice=document.createElement('p');
    // The date is a stated plan, not a deletion/redirect or a claim that retirement has run.
    notice.textContent=Date.now()<Date.parse('2027-01-20T00:00:00+05:30')?
      'Important: This old website will close on 20 January 2027. Use our new website.':
      'Important: The planned move date was 20 January 2027. Please use our new website.';
    const actions=document.createElement('div');actions.className='legacy-site-actions';
    const newSite=document.createElement('a');newSite.href='https://www.justmockai.com/';
    newSite.textContent='www.justmockai.com';newSite.referrerPolicy='no-referrer';
    const backup=document.createElement('a');backup.href='https://sarkaripe.pages.dev/study-backup.html';
    backup.textContent='Back up study progress';backup.referrerPolicy='no-referrer';
    actions.append(newSite,backup);banner.append(notice,actions);
    // Keep the sticky masthead and fixed Studio rail at their existing top.
    const masthead=document.querySelector('body > header.topbar');
    if(masthead)masthead.after(banner);else document.body.prepend(banner);
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',mount,{once:true});else mount();
})();
</script>"""


def apply_legacy_notice(site):
    """Insert one small host-gated script into explicit packaged learner pages."""
    site = Path(site)
    count = 0
    for path in sorted(site.rglob("*.html")):
        relative = path.relative_to(site).as_posix()
        if relative not in TOP_LEVEL and NATIVE.fullmatch(relative) is None:
            continue
        if path.is_symlink() or any(parent.is_symlink() for parent in path.parents if parent.is_relative_to(site)):
            raise ValueError("Unsafe legacy notice target: " + relative)
        html = path.read_text(encoding="utf-8")
        if SCRIPT in html:
            if html.count(SCRIPT) != 1:
                raise ValueError("Duplicate legacy notice")
            count += 1
            continue
        if 'id="legacy-site-move-script"' in html or html.count("</head>") != 1:
            raise ValueError("Unexpected legacy notice HTML: " + relative)
        path.write_text(html.replace("</head>", SCRIPT+"\n</head>",1),encoding="utf-8")
        count += 1
    if not count:
        raise ValueError("No packaged legacy notice targets")
    return count
