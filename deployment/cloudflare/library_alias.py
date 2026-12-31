"""Retire the deployed directory as the native library without moving old-origin learner state."""
from pathlib import Path

# Static Pages path-wide _redirects cannot distinguish the legacy host.
# The native shell remains a useful non-JavaScript, same-origin fallback.
SCRIPT = r"""<script id="legacy-library-route">
(function(){
  if(location.origin!=='https://www.justmockai.com'||!/^\/study-directory(?:\.html)?\/?$/.test(location.pathname))return;
  const destination=new URL('/nursing/',location.origin),params=new URLSearchParams(location.search);
  if(params.getAll('q').length===1)destination.searchParams.set('q',params.get('q').slice(0,150));
  if(location.hash==='#main')destination.hash='#main';
  location.replace(destination.href);
})();
</script>"""


def apply_library_alias(site):
    """Copy the already validated library shell, not any learner data."""
    site=Path(site)
    native=site/"nursing/index.html"
    alias=site/"study-directory.html"
    if native.is_symlink() or alias.is_symlink() or not native.is_file() or not alias.is_file():
        raise ValueError("Missing or unsafe native library/legacy directory")
    text=native.read_text(encoding="utf-8")
    binding='<head><base href="../">'
    canonical='<link rel="canonical" href="https://www.justmockai.com/nursing/">'
    if text.count(binding)!=1 or text.count(canonical)!=1 or 'name="robots"' in text or text.count('href="./nursing/#main"')!=1 or 'id="library"' not in text:
        raise ValueError("Unexpected native library shell")
    text=text.replace(binding,'<head><base href="./"><meta name="robots" content="noindex, follow">'+SCRIPT,1)
    text=text.replace('href="./nursing/#main"','href="./study-directory#main"',1)
    alias.write_text(text,encoding="utf-8")
