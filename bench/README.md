# bench — the rungs

A **rung** measures a trade. Unlike `zig build test`, which asserts invariants
and fails when code is wrong, a rung prints a comparison table and stays useful
even when every arm is right. Keeping rungs separate lets neither pretend to be
the other.

Each rung lives under `rungs/<name>/` with a `bench.zig` entrypoint and a local
`README.md` explaining its table. Every rung runs unconditionally in
`ReleaseFast` from the repository root so timings reflect optimized code rather
than Debug safety checks.

| Rung | Question | Step |
| --- | --- | --- |
| [`vellum`](rungs/vellum/README.md) | What does settling a tree into succinct parentheses cost, and what does it buy? | `zig build bench-vellum` |
| [`quotient`](rungs/quotient/README.md) | Which states, columns, and spellings can no parse tell apart — and is one automaton smaller? | `zig build bench-quotient` |
| [`grain`](rungs/grain/README.md) | Does 64-byte SIMD scanning beat byte-by-byte reads, and does a line index repay building it? | `zig build bench-grain` |
| [`cursor`](rungs/cursor/README.md) | What do neighborhood accessors cost against private walks, and which tree should matchers query? | `zig build bench-cursor` |
| [`gloss`](rungs/gloss/README.md) | How many shipped `.scm` queries compile, stay live, and benefit from ahead-of-time compilation? | `zig build bench-gloss` |

## House rules

- **Print the losing half.** A rung where every row favors the new design has a
  bug. `vellum` loses `parent` by 29x and prints it in its first table.
- **Interleave both arms on one input.** Draw one shuffled visit order and
  alternate arms within each round so thermal drift lands equally on both.
- **Take min-of-N.** Background noise only slows a trial, so the minimum is the
  cleanest estimate of true per-core cost.
- **Consume every result.** Every row folds its work into a checksum so the
  optimizer cannot delete the walk.
- **Assert what is deterministic; print what is not.** Size floors belong as
  error returns. Wall-clock timings on a shared machine are printed for human
  judgment rather than turned into flaky gates.
- **Skip missing fixtures, fail wrong answers.** Fetched corpora under
  `upstream/` print `skipped` when absent; any row that runs and gets the wrong
  answer exits non-zero.
