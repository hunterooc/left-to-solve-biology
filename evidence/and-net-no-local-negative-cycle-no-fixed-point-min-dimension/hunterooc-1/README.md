# Verification artifacts for candidate 4000 (and-net minimum dimension)

Pinned companion to verification note hunterooc-1. Candidate: MoistGavin
commit cb5ffc6dba598cef37a379ddae6de737ce44e021 (run.py sha256
6d8f5cd8...33770, verified before import; candidate code itself is not
redistributed here — fetch it at that commit).

## Reproduce
Requires Python 3, NumPy, python-sat (Cadical153).
- Controls + large-case runs: `code/verify_driver.py`
  (`controls`, `gen N M`, `run scalar|fable N M PART PARTS`); it expects the
  candidate program as `moist_run.py` beside it. Per-run ledger: `code/ledger.jsonl`.
  Both large-case tests consumed the same dumped column stream
  (`cols_N_M.npy` from one `gen` invocation per case), sharded by slice.
- Independent generation, smaller cases: `code/gen.py N M` (uses `code/cgtest.py`);
  logs in `logs/g*.log`.
- Five-variable premise: `code/five.py 5 <budget> s`; log `logs/five5.log`.
- `code/controls.py`, `code/core.py`: Ruet example, brute-force checkers.
- `code/NOTES_CG.md`: derivation notes for the terminal test.

## Supplementary theory (not used in the note's checks)
`theory/`: core-size-at-least-6 material (unique-instability notes, extension
lemma, manifold sweep report, reviews). Distinct parameter from the
candidate's k; linked for interested readers, no claim in the note rests on it.
