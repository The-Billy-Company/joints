# STOP — sealed holdout

This directory is a **sealed holdout**: twenty pinned tree-sitter grammars with
real source files, selected by a pre-written rule and never diagnosed against.
Every headline metric in the repository is tuned against the working corpus in
`upstream/grammars/`; the gap between that corpus and this holdout is our only
out-of-sample estimate of how well the engine generalizes.

**A grammar you diagnose against is no longer held out.** If you are hunting a
wall, leave this folder and use `upstream/grammars/`, `tool/walls.py`,
`tool/standing.py --crooked`, and `research/joinery/`.

## The four rules

1. **Read only aggregates.** `python3 tool/holdout.py gate` prints per-grammar
   totals (`Sealed` row type) — size, `built`, `square`, `crooked`, `soft`,
   `unaudited`, `trued`, and oracle coverage — with no walls, state IDs, byte
   offsets, or trees. `holdout.py prove` verifies nothing finer leaks through.
2. **Looking deeper permanently spends a grammar.** Running:

   ```sh
   python3 tool/holdout.py unseal <grammar> --reason "why this is worth 1/20"
   ```

   records the unsealing in `ledger.json` and retires that grammar into the
   working corpus. There is no command to put it back.
3. **Cross the seal as a shape, never a witness.** If the gate shows a problem,
   reproduce and fix it on a working-corpus grammar or an authored specimen in
   `research/joinery/specimen/`.
4. **Never hand-edit pins or re-roll selection.** `holdout.py select` refuses
   to overwrite `holdout.toml`. Selection is fixed by
   [`research/generalize/SELECTION.md`](../research/generalize/SELECTION.md).

## What lives here

| Path | Tracked | Role |
| --- | --- | --- |
| `README.md` | yes | This seal and its rules |
| [`holdout.toml`](holdout.toml) | yes | Pinned repos, commits, paths, SHA-256 digests, and sizes for all 20 grammars and source files |
| [`eligibility.json`](eligibility.json) | yes | Every roster entry evaluated by selection and which condition dropped it |
| [`oracle.json`](oracle.json) | yes | Which oracle `src/` digest answered each row, updated on every `gate` run |
| `ledger.json` | yes (on first unseal) | Permanent record of every unsealed grammar and its reason |
| `vendor/` | no | Gitignored fetched bytes, restored and hash-checked by `python3 tool/holdout.py fetch` |

The seal is procedural, with tooling enforcing the parts a tool can: the gate
cannot hand back a diagnosis, and unsealing leaves a permanent record.

## Provenance & oracle checks

Every grammar and source file is pinned by commit and SHA-256 and re-hashed by
`python3 tool/holdout.py verify`. Because multiple copies of an oracle can exist
on disk, `gate` records each oracle's `src/` tree digest in `oracle.json`,
flags `FORKED` rows (inspectable with `holdout.py forked <grammar>`), and
detects mid-run rebuilds (`MOVED MID-RUN`) by re-hashing at the end of the run.

See [`research/generalize/`](../research/generalize/SELECTION.md) for the
pre-registered selection rule, predictions, and holdout results.
