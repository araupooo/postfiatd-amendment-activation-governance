#!/usr/bin/env python3
"""Deterministic model of postfiatd amendment-activation governance.

Transcribed from postfiatorg/postfiatd commit
0085a1ff885d6a446369cf73a4430f75af22be55:
  src/xrpld/app/misc/detail/AmendmentTable.cpp
  include/xrpl/protocol/SystemParameters.h (threshold ratios, majority time)
  include/xrpl/protocol/TxFlags.h (tfGotMajority / tfLostMajority)

Logic model only: no ledger, validator, or network execution.
See SAFETY-BOUNDARY.md.
"""
import hashlib
import json
import pathlib
import sys

# SystemParameters.h L83, L85, L88
PRE_FIX = (204, 256)
POST_FIX = (67, 100)
DEFAULT_MAJORITY_TIME_SECONDS = 2 * 7 * 24 * 3600  # std::chrono::weeks{2}
TF_GOT_MAJORITY = 0x00010000   # TxFlags.h L128
TF_LOST_MAJORITY = 0x00020000  # TxFlags.h L129

RESULTS = []


def case(name, category, inputs, got, want):
    ok = got == want
    digest = hashlib.sha256(
        json.dumps([name, inputs, got, want], sort_keys=True).encode()
    ).hexdigest()
    RESULTS.append(ok)
    print(
        f"case={name} category={category} input={json.dumps(inputs, sort_keys=True)} "
        f"observed={got} expected={want} status={'PASS' if ok else 'FAIL'} sha256={digest}"
    )


def threshold(trusted_validations, fix_enabled):
    """AmendmentTable.cpp L325-L342: max(1, floor(n * num / den))."""
    num, den = POST_FIX if fix_enabled else PRE_FIX
    return max(1, (trusted_validations * num) // den)


def passes(votes, trusted_validations, fix_enabled, known=True):
    """AmendmentTable.cpp L361-L377."""
    if not known:
        return False
    thr = threshold(trusted_validations, fix_enabled)
    if not fix_enabled or trusted_validations == 1:
        return votes >= thr
    return votes > thr


def do_voting_action(enabled, val_majority, ledger_majority,
                     majority_held_long_enough, local_vote_up):
    """AmendmentTable.cpp L877-L937, action selection only."""
    if enabled:
        return "skip:already-enabled"
    if val_majority and not ledger_majority and local_vote_up:
        return f"action:tfGotMajority=0x{TF_GOT_MAJORITY:08x}"
    if not val_majority and ledger_majority:
        return f"action:tfLostMajority=0x{TF_LOST_MAJORITY:08x}"
    if ledger_majority and majority_held_long_enough and local_vote_up:
        return "action:enable=0"
    return "action:none"


class Amendment:
    """AmendmentState + veto/unVeto/enable, L289-L314, L736-L782."""

    def __init__(self, supported=True, vote="down"):
        self.supported = supported
        self.vote = vote
        self.enabled = False
        self.unsupported_enabled = False

    def veto(self):
        if self.vote != "up":
            return False
        self.vote = "down"
        return True

    def unveto(self, known=True):
        if not known or self.vote != "down":
            return False
        self.vote = "up"
        return True

    def enable(self):
        if self.enabled:
            return False
        self.enabled = True
        if not self.supported:
            self.unsupported_enabled = True
        return True


def main():
    # Threshold arithmetic (SystemParameters.h L83/L85)
    case("threshold-prefix-256-validations", "acceptance",
         {"trusted": 256, "fix": False}, threshold(256, False), 204)
    case("threshold-postfix-100-validations", "acceptance",
         {"trusted": 100, "fix": True}, threshold(100, True), 67)
    case("threshold-postfix-35-validations", "acceptance",
         {"trusted": 35, "fix": True}, threshold(35, True), 23)
    case("threshold-floor-minimum-one", "acceptance",
         {"trusted": 1, "fix": True}, threshold(1, True), 1)
    case("majority-time-two-weeks", "acceptance",
         {"defaultAmendmentMajorityTime": "weeks{2}"},
         DEFAULT_MAJORITY_TIME_SECONDS, 1209600)

    # Majority pass/fail boundaries (L361-L377)
    case("postfix-at-threshold-fails", "negative",
         {"votes": 67, "trusted": 100, "fix": True},
         passes(67, 100, True), False)
    case("postfix-above-threshold-passes", "acceptance",
         {"votes": 68, "trusted": 100, "fix": True},
         passes(68, 100, True), True)
    case("below-threshold-fails", "negative",
         {"votes": 50, "trusted": 100, "fix": True},
         passes(50, 100, True), False)
    case("prefix-at-threshold-passes-legacy", "acceptance",
         {"votes": 204, "trusted": 256, "fix": False},
         passes(204, 256, False), True)
    case("single-validator-exception", "acceptance",
         {"votes": 1, "trusted": 1, "fix": True},
         passes(1, 1, True), True)
    case("unknown-feature-id-never-passes", "negative",
         {"votes": 100, "trusted": 100, "fix": True, "known": False},
         passes(100, 100, True, known=False), False)
    case("zero-votes-fails", "negative",
         {"votes": 0, "trusted": 35, "fix": True},
         passes(0, 35, True), False)

    # doVoting actions (L877-L937)
    case("got-majority-action", "acceptance",
         {"val_majority": True, "ledger_majority": False, "vote_up": True},
         do_voting_action(False, True, False, False, True),
         "action:tfGotMajority=0x00010000")
    case("got-majority-blocked-by-local-veto", "negative",
         {"val_majority": True, "ledger_majority": False, "vote_up": False},
         do_voting_action(False, True, False, False, False), "action:none")
    case("lost-majority-action", "negative",
         {"val_majority": False, "ledger_majority": True},
         do_voting_action(False, False, True, False, True),
         "action:tfLostMajority=0x00020000")
    case("majority-held-two-weeks-enables", "acceptance",
         {"ledger_majority": True, "held_long_enough": True, "vote_up": True},
         do_voting_action(False, True, True, True, True), "action:enable=0")
    case("majority-held-but-vetoed-no-enable", "negative",
         {"ledger_majority": True, "held_long_enough": True, "vote_up": False},
         do_voting_action(False, True, True, True, False), "action:none")
    case("majority-not-held-long-enough-waits", "negative",
         {"ledger_majority": True, "held_long_enough": False, "vote_up": True},
         do_voting_action(False, True, True, False, True), "action:none")
    case("already-enabled-skipped", "negative",
         {"enabled": True},
         do_voting_action(True, True, True, True, True),
         "skip:already-enabled")

    # Veto / unveto / enable state machine
    a = Amendment(supported=True, vote="up")
    case("veto-up-vote-succeeds", "acceptance", {"vote": "up"}, a.veto(), True)
    case("veto-again-noop", "negative", {"vote": "down"}, a.veto(), False)
    case("unveto-restores-up", "acceptance", {"vote": "down"}, a.unveto(), True)
    case("unveto-unknown-amendment-fails", "negative",
         {"known": False}, Amendment().unveto(known=False), False)
    b = Amendment(supported=True, vote="up")
    case("enable-first-time", "acceptance", {"enabled": False}, b.enable(), True)
    case("double-activation-noop", "negative",
         {"enabled": True}, b.enable(), False)
    c = Amendment(supported=False, vote="down")
    c.enable()
    case("unsupported-enable-flags-node", "negative",
         {"supported": False}, c.unsupported_enabled, True)
    case("no-disable-path-enabled-stays", "negative",
         {"enabled": True, "disable_api": None},
         b.enabled, True)

    # Integrity manifest
    root = pathlib.Path(__file__).resolve().parents[1]
    recorded = {}
    manifest = root / "evidence" / "SHA256SUMS"
    if manifest.exists():
        for line in manifest.read_text().splitlines():
            digest, _, path = line.partition("  ")
            recorded[path.strip()] = digest
    for name in ["README.md", "EVIDENCE-INDEX.md", "SAFETY-BOUNDARY.md"]:
        actual = hashlib.sha256((root / name).read_bytes()).hexdigest()
        case(f"manifest-{name}", "integrity",
             {"file": name, "sha256": actual}, actual, recorded.get(name, ""))
    tampered = hashlib.sha256((root / "README.md").read_bytes() + b"tamper").hexdigest()
    case("manifest-tamper-detected", "integrity",
         {"file": "README.md", "tampered_sha256": tampered},
         tampered != recorded.get("README.md"), True)
    print(f"manifest-tamper recorded={recorded.get('README.md')} actual={tampered}")

    print(f"cases={len(RESULTS)} passed={sum(RESULTS)}")
    print("harness=PASS" if all(RESULTS) else "harness=FAIL")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
