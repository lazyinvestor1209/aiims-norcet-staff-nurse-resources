#!/usr/bin/env bash
# The same exact static homepage contract is checked before and after deployment.
set -euo pipefail
if [[ $# -ne 1 || ! -s "$1" ]]; then
  echo "::error::Provide the nonempty homepage HTML file to verify." >&2
  exit 1
fi
if ! grep -Fq -- '<title>JustMockAI Nursing | NORCET &amp; Staff Nurse Practice</title>' "$1"; then
  echo "::error::Published Nursing homepage title does not match JustMockAI." >&2
  exit 1
fi
if ! grep -Fq -- '<span>JustMock<span class="brand-accent">AI</span><small>NURSING</small></span>' "$1"; then
  echo "::error::Published Nursing homepage wordmark does not match JustMockAI." >&2
  exit 1
fi
