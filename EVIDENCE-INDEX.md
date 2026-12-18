# Evidence Index

Pinned upstream: `postfiatorg/postfiatd` commit
`0085a1ff885d6a446369cf73a4430f75af22be55`. Line citations are to
`src/xrpld/app/misc/detail/AmendmentTable.cpp` (1,084 lines) unless
stated, verified in a local sparse checkout of the pinned commit on
2026-12-18. Threshold ratios: `include/xrpl/protocol/SystemParameters.h`
L83, L85; majority time L88; action flags
`include/xrpl/protocol/TxFlags.h` L128-L129; feature registration
process `include/xrpl/protocol/Feature.h` L11-L60.

Command for all executed cases: `bash run_all.sh` (exit 0,
`harness=PASS`); unedited output in `evidence/harness.log` with full
input JSON and full SHA-256 per case.

## Inventory of the activation path

| Stage | Source |
|---|---|
| Feature registration (`XRPL_FEATURE`/`XRPL_FIX` macro, `Supported`, `VoteBehavior`) | Feature.h L11-L60 |
| Supported amendments parsed into state, default vote by behavior | AmendmentTable.cpp L555-L583 |
| Config `[amendments]` / `[veto_amendments]` sections | L584-L627 |
| Persisted veto/unveto votes read from wallet db; obsolete vote immutable | L628-L660 |
| Majority threshold computation | L325-L342 |
| Majority pass check | L361-L377 |
| Veto / unveto | L736-L760 |
| Enable (one-way) | L762-L782 |
| Validation vote set (supported + up + not enabled) | L815-L843 |
| Voting actions got/lost majority, enable after majority time | L877-L937 |
| Validated-ledger enable + unsupported-majority tracking | L956-L991 |

## A. Acceptance claims (verified by harness)

| ID | Claim | Source | Cases |
|---|---|---|---|
| A1 | Pre-fix threshold = floor(256 × 204/256) = 204 | L328-L334, SystemParameters.h L83 | `threshold-prefix-256-validations` |
| A2 | Post-fix threshold = floor(100 × 67/100) = 67; floor(35 × 67/100) = 23 | L335-L341, L85 | `threshold-postfix-100-validations`, `threshold-postfix-35-validations` |
| A3 | Threshold floor is 1 | L330, L336 `std::max(1L, ...)` | `threshold-floor-minimum-one` |
| A4 | Default majority time is two weeks (1,209,600 s) | SystemParameters.h L88 | `majority-time-two-weeks` |
| A5 | Post-fix votes strictly above threshold pass (68/100) | L376 | `postfix-above-threshold-passes` |
| A6 | Pre-fix at-threshold passes under legacy `>=` (204/256) | L372-L374 | `prefix-at-threshold-passes-legacy` |
| A7 | Single trusted validation is the exception: 1/1 passes post-fix | L372-L374 | `single-validator-exception` |
| A8 | Validator majority without ledger majority + local up-vote → `tfGotMajority` (0x00010000) | L903-L909, TxFlags.h L128 | `got-majority-action` |
| A9 | Ledger majority held ≥ majority time + local up-vote → enable action 0 | L915-L923 | `majority-held-two-weeks-enables` |
| A10 | Veto flips up→down; unveto restores down→up | L736-L760 | `veto-up-vote-succeeds`, `unveto-restores-up` |
| A11 | First enable succeeds | L762-L782 | `enable-first-time` |

## N. Negative / boundary claims (verified by harness)

| ID | Claim | Source | Cases |
|---|---|---|---|
| N1 | Post-fix at-threshold fails: 67/100 is not a majority | L367-L376 | `postfix-at-threshold-fails` |
| N2 | Below-threshold activation fails (50/100, 0/35) | L361-L377 | `below-threshold-fails`, `zero-votes-fails` |
| N3 | Unknown feature id never passes, even at 100/100 | L364-L365 | `unknown-feature-id-never-passes` |
| N4 | Local veto blocks got-majority action | L903-L905 (vote must be up) | `got-majority-blocked-by-local-veto` |
| N5 | Veto during activation window blocks enable action | L915-L918 | `majority-held-but-vetoed-no-enable` |
| N6 | Majority not held long enough waits (no action) | L917 | `majority-not-held-long-enough-waits` |
| N7 | Lost validator majority with ledger majority → `tfLostMajority` (0x00020000) | L910-L914, TxFlags.h L129 | `lost-majority-action` |
| N8 | Already-enabled amendment is skipped in voting | L877-L882 | `already-enabled-skipped` |
| N9 | Double activation is a no-op returning false | L767-L768 | `double-activation-noop` |
| N10 | Veto of a down vote and unveto of unknown amendment are no-ops | L740-L741, L752-L753 | `veto-again-noop`, `unveto-unknown-amendment-fails` |
| N11 | Enabling an unsupported amendment sets the unsupported-enabled flag | L772-L777 | `unsupported-enable-flags-node` |
| N12 | No disable path: enabled state has no transition back | L297-L302, absence of disable in AmendmentTable | `no-disable-path-enabled-stays` |

## S. Scoped safety/invariant claims

| ID | Invariant | Basis |
|---|---|---|
| S1 | Activation is supermajority-gated in both regimes; the post-fix regime cannot activate at exactly 67% | A2, A5, N1 |
| S2 | A single node's veto cannot stop network activation, but it stops this node's got-majority and enable actions | N4, N5 (local scope only) |
| S3 | Enable is irreversible in this layer; remediation is supersession by a later amendment, not emergency disable | N12, L297-L302 |
| S4 | Unsupported-but-enabled is detectable state, not silent | N11 |

## I. Integrity claims

| ID | Claim | Cases |
|---|---|---|
| I1 | Key files match committed SHA-256 manifest | `manifest-README.md`, `manifest-EVIDENCE-INDEX.md`, `manifest-SAFETY-BOUNDARY.md` |
| I2 | Tamper of a manifested file is detected with full digests printed | `manifest-tamper-detected` |

## Documented-only / unproven

- **Documented only:** feature registration governance process
  (Feature.h L11-L60: DefaultNo indefinitely, DefaultYes only for
  communicated high-priority fixes, never Supported::yes →
  Supported::no after release). Process text, not executed.
- **Documented only:** config-section and wallet-db vote persistence
  behaviour (L584-L660), obsolete-vote immutability.
- **Unproven:** live validator voting, flag-ledger pseudo-transaction
  application, amendment-blocked node behaviour, UNL/trust effects,
  and any network configuration. See `SAFETY-BOUNDARY.md`.
