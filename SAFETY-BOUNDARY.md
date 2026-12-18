# Safety Boundary — What This Pack Does Not Prove

- **No live network execution.** No validator voted, no flag ledger
  was produced, no pseudo-transaction was applied, and no amendment
  was activated on any network. The harness is a deterministic
  transcription of the pinned decision logic.
- **Transcription risk.** Mitigated by line-level citations and the
  sparse-checkout commands in `README.md`; a mirrored transcription
  and documentation error would still pass.
- **Single pinned commit.** All citations are to postfiatd commit
  `0085a1ff885d6a446369cf73a4430f75af22be55`. Other commits, the
  actual enabled-amendment set on any live network, and whether
  `fixAmendmentMajorityCalc` is enabled anywhere are not established
  here.
- **Veto scope.** The modelled veto is one node's local vote. This
  pack does not prove anything about network-wide veto power,
  validator collusion, UNL composition, or governance capture.
- **Emergency disable.** The absence claim (N12) covers
  `AmendmentTable` at the pinned commit. Operational mitigations
  outside this layer (config, binary rollback, superseding
  amendment) were not audited.
- **Amendment-blocked behaviour, ledger application of
  tfGotMajority/tfLostMajority pseudo-transactions, and
  majorityAmendments bookkeeping in the ledger layer** are outside
  the transcribed scope and unproven here.
- **Not claimed:** production readiness, mainnet governance safety,
  economic safety, or that any specific amendment should or should
  not activate.
