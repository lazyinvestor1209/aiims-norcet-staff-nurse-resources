"""Audit packaged JustMockAI public text without rewriting learner assets or logging sensitive values."""
import re


def audit_public(site):
    """Scan output without printing matched secrets. Fail on high-confidence credential signatures."""
    extensions = {".html", ".js", ".mjs", ".css", ".md", ".json", ".svg", ".txt", ".xml", ".webmanifest"}
    secrets = re.compile(
        r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----"
        r"|\bgh[pousr]_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{50,}\b"
        r"|\b(?:AKIA|ASIA)[A-Z0-9]{16}\b|\b(?:sk_live_|rk_live_|sb_secret_)[A-Za-z0-9_-]{16,}\b"
    )
    owner_markers = re.compile(r"\b(?:firoz(?:[ ._-]+kumar)?|lazyinvestor1209|priyankaverma12-rn12)\b", re.I)
    credential_assignment = re.compile(
        r"""(?i)\b(?:password|api[_-]?key|client[_-]?secret|access[_-]?token)\s*[:=]\s*["'][^"'\r\n]{8,}["']"""
    )
    credential_files = owner_files = assignment_files = scanned = 0
    for path in site.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in extensions:
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeError:
            continue
        scanned += 1
        if secrets.search(content):
            credential_files += 1
        if path.suffix.lower() in {".js", ".mjs", ".json", ".html"} and credential_assignment.search(content):
            assignment_files += 1
        if owner_markers.search(content):
            owner_files += 1
    print(f"Public privacy audit: {scanned} text files checked; {owner_files} with legacy/personal markers; {credential_files} with high-confidence credential signatures; {assignment_files} with generic credential-like literals needing review.")
    if credential_files:
        raise RuntimeError("Public build blocked: possible exposed credentials require private review and rotation. Values are not logged.")
    # Legacy source-cache bytes remain intact for the question identity and
    # deployment verification contract. Report them, not an absolute clean claim.
    return owner_files

