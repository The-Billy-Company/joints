# Native Rust engine

This Cargo workspace implements the safe-Rust migration of joints from
[`RUST_REBUILD_PLAN.md`](../RUST_REBUILD_PLAN.md) and
[`RUST_DESIGN.md`](../RUST_DESIGN.md). It is independent of the C-wrapping
binding in [`bindings/rust/`](../bindings/rust/README.md): grammar compilation,
LALR(1) parsing, incremental documents, scanner programs, `.scm` queries,
V3/S4 artifacts, all eight CLI verbs, and the 62-function C ABI 2 adapter run
in Rust, while regex matching reuses the sibling `irgx` native library.

**Status**: Experimental. Zig remains the default runtime until performance,
memory, sealed-holdout, and rollback cutover gates pass.

| Path | Role |
| --- | --- |
| `joints-engine` (`src/`) | Safe-Rust (`forbid(unsafe_code)`) compiler, parser, incremental `Document`, `Query`, `Bank`, and `joints-rs` CLI |
| `joints-ffi` (`ffi/`) | C ABI 2 (`libjnt`) cdylib/staticlib boundary implementing `include/jnt.h` |
| [`PERFORMANCE.md`](PERFORMANCE.md) | Profiling follow-ons, Rust/Zig latency and RSS ratios, and candidate checkpoints |
| [`DELIVERY.md`](DELIVERY.md) | Source export, archive normalization, `native108` packaging, and installed checks |
| [`CUTOVER.md`](CUTOVER.md) | Qualification, activation, and rollback requirements |
| [`SAFETY.md`](SAFETY.md) | Memory, ownership, FFI boundary, and ASan contracts |

## Build and verify

Builds expect the sibling `../../irregex` checkout so `tool/rust.py` can build
and verify the `irgx` native boundary archive (namespacing private PCRE2
symbols while exposing all 108 public IRGX functions). From the repository
root:

```sh
mise exec zig@0.16.0 python@3.12.15 -- python3 tool/rust.py test --irgx-abi-family=irgx-abi2-108-munch-image1 --locked --workspace
mise exec zig@0.16.0 python@3.12.15 -- python3 tool/rust.py clippy --irgx-abi-family=irgx-abi2-108-munch-image1 --locked --workspace --all-targets --all-features -- -D warnings
mise exec python@3.12.15 -- python3 tool/rust.py fmt -p joints-engine -p joints-ffi --check
mise exec zig@0.16.0 python@3.12.15 -- python3 tool/rust.py build --irgx-abi-family=irgx-abi2-108-munch-image1 --locked --release --workspace
rust/target/release/joints-rs parse test/grammar/json.json research/joinery/corpus/ledger.json --all --json --mend=none --no-supply
```

- **Lint policy**: The workspace enforces deny-by-default compiler and Clippy
  lints across Rust 1.85 and the qualification toolchain. `joints-engine` forbids
  `unsafe`; `joints-ffi` isolates all raw-pointer boundary code.
- **Archive & qualification helpers**: Use `tool/rust_archive.py` to normalize
  `libjnt.a` member names for Rust LTO, `tool/rust_qualify.py` to record dual-
  toolchain qualification runs, `tool/rust_bundle.py` to package verified
  candidates, and `tool/migration.py` to replay frozen reference cases. See
  [static typing for the Rust archive proof](../tool/README.md#static-typing-for-the-rust-archive-proof)
  for mypy checks on the verifier scripts.
- **macOS SDK note**: If your default SDK cannot link with the installed
  linker, prefix Cargo commands with `SDKROOT=/path/to/MacOSX.sdk`.

## Native interface

```rust,no_run
use joints_engine::CompiledGrammar;

let grammar = CompiledGrammar::compile(&std::fs::read("grammar.json")?)?;
let mut session = grammar.session();
let tree = session.parse(b"{\"answer\":42}")?;
assert!(tree.confidence().is_strict());
drop(session);
assert_eq!(tree.root().unwrap().name(), "document");
# Ok::<(), Box<dyn std::error::Error>>(())
```

- **Parsing & sessions**: Share one immutable `CompiledGrammar` across workers
  and create one mutable `Session` per worker. `parse` is strict (retaining a
  `partial_tree` on refusal); `parse_partial` returns the forest and stop
  evidence. Snapshots own their source and grammar so borrowed nodes cannot
  outlive them.
- **Incremental documents**: `Document::new(grammar, source)` and
  `document.edit(span, replacement)` publish new snapshots atomically or keep
  the prior version intact on operational error. `DocumentOptions.policy`
  chooses `Prove`, `Snap`, `Whole`, or `Cold`, with bounded proof caches (32 MiB
  metadata cap) and per-operation cost reporting via `document.cost()`.
- **Queries & banks**: `Query::compile(grammar, source)` runs against snapshots
  with an explicit `ForeignPolicy` and finite budgets. `Bank::open(path)` loads
  grammar JSON, V3/S4 native artifacts, or sorted multi-language banks; legacy
  Zig folios must be re-minted from grammar JSON.
- **C ABI (`joints-ffi`)**: Implements all 62 functions in
  [`include/jnt.h`](../include/jnt.h) with non-recycled handle tokens,
  per-parser locks, thread-local errors, and contained boundary panics. Native
  Rust callers should depend directly on `joints-engine`.
