# research — claims, prior art, and falsifiers

This directory holds joints's research record, separate from production code.
Each dossier separates three questions engineering prose usually blurs: **what
is claimed**, **what prior art already knew**, and **what evidence could prove
the claim wrong**. Investigations write `PREDICTION-*` files before measuring
and `RESULT-*` files after.

Start with [`LANDSCAPE.md`](LANDSCAPE.md) for the architectural map, five
monoids, vocabulary, and proof order.

| Path | Focus |
| --- | --- |
| [`LANDSCAPE.md`](LANDSCAPE.md) | Whole-system map: tree-sitter measurements, five monoids, `irregex` requirements, and proof order |
| [`joinery/`](joinery/CLAIM.md) | Core algebraic parsing claim ([`CLAIM.md`](joinery/CLAIM.md)), prior art ([`PRIOR_ART.md`](joinery/PRIOR_ART.md)), test rungs ([`TESTING.md`](joinery/TESTING.md)), specimens, and per-grammar dossiers |
| [`customary/`](customary/CLAIM.md) | Turning stateful external scanners into data-driven bytecode programs stored in folios |
| [`collate/`](collate/README.md) | Head-to-head scoreboard against tree-sitter across 30 grammars (size, speed, externals, honesty) |
| [`generalize/`](generalize/SELECTION.md) | Pre-registered selection rule, predictions, and results for the 20-grammar sealed holdout |
| [`generation/`](generation/README.md) | Artifact-identity stamping and reconciliation against concurrent rebuilds |
| [`keystroke/`](keystroke/README.md) | Incremental re-parse cost analysis: prefix/suffix reuse and mended-forest guards |
| [`press/`](press/README.md) | Reproducible folio minting, precedence-rank scoping, and residual-conflict studies |
| [`seams/`](seams/README.md) | Padding-byte and uninitialized-memory audits across persisted and hashed structs |

When a claim fails, it gets a `CLOSED.md` beside it rather than a quiet
deletion — a recorded dead end saves someone else a month of rediscovery.
