# Execution Environment

Recorded 2026-12-18 (UTC).

| Item | Value |
|---|---|
| Upstream repository | `https://github.com/postfiatorg/postfiatd` |
| Pinned commit | `0085a1ff885d6a446369cf73a4430f75af22be55` |
| Primary source | `src/xrpld/app/misc/detail/AmendmentTable.cpp` (1,084 lines) |
| Threshold constants | `include/xrpl/protocol/SystemParameters.h` L83 (204/256), L85 (67/100), L88 (majority time two weeks) |
| Action flags | `include/xrpl/protocol/TxFlags.h` L128-L129 |
| This pack | `https://github.com/araupooo/postfiatd-amendment-activation-governance` |
| OS / runtime | Linux x86_64, Python 3.12.3, standard library only |
| Network | Not required; no node, validator, or endpoint used |
| Secrets | None included |

Verification: `bash run_all.sh` (manifest check before regeneration,
harness, manifest re-check; exit 0, `cases=31 passed=31`,
`harness=PASS`). CI runs the same plus a tamper-abort job.
