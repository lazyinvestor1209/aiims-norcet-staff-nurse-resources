"""Verify the actual candidate build excludes the entire held account service and UI."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'deployment/cloudflare/public'
assert (OUT/'index.html').is_file() and (OUT/'ssc/index.html').is_file()
for path in ('account.html','account.css','account.js','api/account','services/learner-account'):
    assert not (OUT/path).exists(),path
for file in OUT.rglob('*.html'):
    content=file.read_text(encoding='utf-8')
    assert './account.html' not in content and '/api/account/' not in content,file
print('Actual static candidate retains guest routes and contains no held account page, links or API source.')
