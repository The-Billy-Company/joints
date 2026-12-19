# tool — validation, benchmark, and release scripts

Stdlib-only `python3` scripts that reproduce every measurement, differential
check, holdout gate, and release artifact in this repository. Nothing here is
built or imported by the Zig or Rust packages.

All scripts follow the CLI exit-code convention: **0** ran and passed, **1** a
clean negative answer, **2** operational error. Board comparisons in
`standing.py` add **3** (artifacts moved mid-run) and **4** (the two boards are
not comparable).

## Corpus & repository gates

| Script | What it does |
| --- | --- |
| `grammars.py` | Fetches (`fetch`), hashes offline (`verify`), and lists (`status`, `list`) the pinned grammars in [`grammars.toml`](../grammars.toml) into gitignored `upstream/grammars/` |
| `roll.py` | Verifies every `src/**/*_test.zig` is registered in `src/proof.zig`, production code never imports tests, and self-freeing types are reached by `src/idiom.zig` |
| `sole.py` | Audits `tool/*.py` so shared rules (`stamp`, `differential`, corpus lists) keep one authoritative owner (`--list`, `--probe`) |
| `rung1.py` | Checks the three core algebraic claims across the corpus: zero residual conflicts, associative segment products, and residue <= 2 |
| `abide.py` | Used by `.githooks/pre-push` to verify table-press changes still abide by hand verdicts |

```sh
python3 tool/grammars.py fetch
python3 tool/grammars.py verify
python3 tool/roll.py
python3 tool/rung1.py
```

`zig build test` embeds [`test/grammar/json.json`](../test/grammar/json.json)
directly and never needs a network fetch; `grammars.py verify` checks that the
committed copy still matches its pin.

## Differential, coverage & soundness

tree-sitter is strictly a dev-only oracle installed under gitignored
`.local/differential/` (`differential.py install`) — joints never links,
vendors, or ships it. If no CLI is installed, oracle scripts report what is
missing and exit `0`.

| Script | What it does |
| --- | --- |
| `differential.py` | Compares joints's trees against tree-sitter on the same pinned `grammar.json` bytes (`run`, `show`, `spans`, `sandbox`, `scanners`) using per-language locks and per-lane seats |
| `standing.py` | Main 30-grammar board separating coverage (`stand`), tree structure (`shape`), and oracle agreement (`trued`), plus `--damage`, `--against`, `--twice`, `--settle`, and `--cite` |
| `sound.py` | Checks `Quire.survey` across the roster: every node reached once, children inside parent spans, siblings disjoint and in source order |
| `census.py` | Classifies every grammar's stopping wall (`whole`, `unclosed`, `lexical`, `state`) and blind external count |
| `shear.py` | Walks top-level construct prefixes to separate single-refusal shadows from real structural failures |
| `walls.py` | Peels grammars cold and `warm` to count distinct walls, classify defect families (`board`), and run CI family/folio-parity checks (`gate`) |
| `recover.py` & `resync.py` | Tests broken inputs (`research/joinery/broken/`), valid-input refusals (`--valid`), and upper-bound resynchronization reach |
| `specimen.py` & `absent.py` | Measures exercised external scanners (`specimen.py coverage`/`run`) and grammar spellings never presented by the corpus (`absent.py`) |
| `budge.py` | Audits JSON record fields across `tool/` and `research/` to find flat, silent, or unwired columns (`verify` runs in CI) |
| `holdout.py` | Enforces the sealed 20-grammar holdout under [`holdout/`](../holdout/README.md) (`fetch`, `verify`, `gate`, `unseal`, `forked`) |

## Benchmarks & complexity

| Script | What it does |
| --- | --- |
| `bench.py` | Compares joints against tree-sitter across 6 cost axes (`artifact`, `install`, `press`, `throughput`, `startup`, `memory`) using its own ReleaseFast build and `bench.baseline.json` (`run`, `verify`, `record`) |
| `order.py` | Complexity ratio gate over [`research/joinery/order/`](../research/joinery/order/README.md): same bytes and nodes in reversed order must stay within 1.6x |
| `likeness.py` | Compares real corpus files against generated `order.py` pairs to calibrate synthetic throughput rows |

## `pin.py` - a path is not a version

Multiple lanes share `zig-out/`, so comparing a bare path can silently measure
a rebuilt binary. `pin.py` builds into gitignored `.local/pin/<name>/` with a
recorded source digest, commit, flags, and binary SHA-256 that `stamp.py`
recognizes.

```sh
python3 tool/pin.py build --name before
eval "$(python3 tool/pin.py arm before)"          # exports JOINTS_BIN, JOINTS_WORK, JOINTS_LANE
python3 tool/standing.py --json > before.json

python3 tool/pin.py build --name after
eval "$(python3 tool/pin.py arm after)"
python3 tool/standing.py --against=before.json --mine=src/press/
```

- `stamp.py` stamps every measurement with the binary's source digest and flags
  `TOLD`, `STALE`, `DRIFT`, or `MOVED` hazards, and owns the shared `behind`,
  `verdict`, `outcome`, and `ask` parser-output helpers.
- `still.py` attaches a tree witness to every board so `--against` and
  `--twice` refuse comparisons when another lane edited unclaimed files (exit
  `4`).
- `attest.py` digests each oracle's `src/` tree so boards report which oracle
  copy actually answered.

## Rust migration & release

| Path | What it does |
| --- | --- |
| `rust.py` | Builds and tests [`rust/`](../rust/README.md) against a verified sibling `irgx` native archive |
| `rust_qualify.py`, `rust_archive.py`, `rust_bundle.py`, `migration.py` | Dual-toolchain qualification, LTO-safe static archive normalization, candidate bundling, and frozen reference replay |
| [`release/`](release/README.md) | Builds, verifies, and probes native archives, Python wheels/sdists, and Cargo crates |
| [`publisher/`](publisher/README.md) | Verifies signed release tags, workflow OIDC identity, and artifact digests for recovery and publication |

## Static typing for the Rust archive proof

From the repository root, install `requirements-typing.txt` into a Python 3.12+
environment and run `python -m mypy`. The root `pyproject.toml` strictly checks
`rust_archive.py`, `rust_static_boundary.py`, and `rust_boundary_types.py` with
no dynamic `Any` expressions and explicit byte/string separation. Binary
`struct` results are typed at the decode boundary, and type definitions are
imported only for static checking so shipped verifiers stay stdlib-only.

The Python binding has its own strict configuration under `bindings/python/`.
Other tooling and historical research scripts sit outside this check's scope.
