# Postfiatd Amendment Activation Governance Evidence Framework

Commit-pinned governance audit of the amendment activation path in
`postfiatorg/postfiatd` at commit
`0085a1ff885d6a446369cf73a4430f75af22be55`, with a deterministic
state-transition harness and a claim-to-evidence index separating
verified, documented-only, and unproven claims.

Headline findings, each tied to source lines in `EVIDENCE-INDEX.md`:

- Majority threshold is ratio-based with two regimes: pre-fix
  `204/256` with `>=` comparison, post-fix (`fixAmendmentMajorityCalc`)
  `67/100` with strict `>` comparison, single-validator exception.
- Activation requires validator majority, then ledger majority held
  for the majority time (default two weeks), and a local up-vote at
  the enabling step; a local veto blocks both the got-majority action
  and the enable action on this node.
- Enable is a one-way switch: there is no disable or emergency-stop
  path in `AmendmentTable` — an enabled amendment "can never be
  disabled, but it can be superseded by a subsequent amendment"
  (AmendmentTable.cpp L297-L302). Double activation is a no-op.
- Unknown feature ids never pass the majority check; enabling an
  unsupported amendment flags the node (`unsupportedEnabled_`).

## Contents

| File | Purpose |
|---|---|
| `EVIDENCE-INDEX.md` | Claims mapped to source lines, cases, commands, labels |
| `ENVIRONMENT.md` | Pinned references and runtime |
| `SAFETY-BOUNDARY.md` | What is not proven |
| `harness/model.py` | Deterministic transcription of the governance logic |
| `evidence/harness.log` | Unedited harness output, full SHA-256 per case |
| `evidence/SHA256SUMS` | SHA-256 manifest |
| `evidence/transcript.txt` | Clean-clone reproduction transcript |
| `run_all.sh` | One-command reproduction |

## Reproduce (offline)

```bash
git clone https://github.com/araupooo/postfiatd-amendment-activation-governance.git
cd postfiatd-amendment-activation-governance
bash run_all.sh
```

Expected: exit `0`, `cases=31 passed=31`, `harness=PASS`, manifest
`: OK` lines. Python 3 standard library only; no network, node, or
validator is required. This is a logic model, not a network
execution (see `SAFETY-BOUNDARY.md`).

Re-check citations against the pinned upstream commit:

```bash
git clone --filter=blob:none --sparse https://github.com/postfiatorg/postfiatd.git
cd postfiatd
git sparse-checkout set src/xrpld/app/misc include/xrpl/protocol
git checkout 0085a1ff885d6a446369cf73a4430f75af22be55
sed -n '325,377p' src/xrpld/app/misc/detail/AmendmentTable.cpp
```
