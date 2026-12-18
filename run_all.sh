#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ -f evidence/SHA256SUMS ]; then
  sha256sum -c evidence/SHA256SUMS
fi
python3 harness/model.py | tee evidence/harness.log
grep -q '^harness=PASS$' evidence/harness.log
sha256sum README.md EVIDENCE-INDEX.md SAFETY-BOUNDARY.md ENVIRONMENT.md \
  harness/model.py evidence/harness.log > evidence/SHA256SUMS
sha256sum -c evidence/SHA256SUMS
