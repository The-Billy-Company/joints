# joints

joints is an experimental parsing engine written in Zig. It is designed around
two goals:

- **Grammars as data, not generated C**: joints imports tree-sitter
  `grammar.json` files and compiles them into compact, memory-mapped data files
  — a **folio** for one language, or a **codex** for many. One native binary
  and one `libjnt` library parse every language without a per-language C
  compiler, shared library, or tree-sitter runtime.
- **Parsing as algebra**: Lexing, LR stack effects, tree shape, and error
  recovery share one associative model composed along a balanced tree
  (**spine**). Edits recompute only the `O(log n)` products above the change,
  and repairs are recorded as explicit scars rather than invented `ERROR` nodes.

We built joints because compiling every grammar into a multi-megabyte C program
turns language support into a build and distribution problem. Treating a grammar
as a verified data artifact lets one engine parse source, maintain live trees
across edits, and run compiled `.scm` queries in process.

| Folder | Contents |
| --- | --- |
| [`src/press/`](src/press/README.md) | Tree-sitter `grammar.json` importer, LALR(1) table builder, and conflict resolution |
| [`src/folio/`](src/folio/README.md) | Fail-closed, mmap-able, BLAKE3-sealed single-language folios and multi-language codices |
| [`src/kernel/`](src/kernel/) | SIMD line indexing (`grain`), state-directed lexing (`lex`), stack effects (`joint`), AVL `spine`, live/succinct trees (`quire`/`vellum`), incremental `weave`, and compiled `.scm` queries (`gloss`) |
| [`src/surface/abi/`](src/surface/abi/README.md) & [`include/jnt.h`](include/jnt.h) | Native C ABI (`libjnt`, ABI 2) and the eight-verb `joints` CLI (`src/surface/face/`) |
| [`bindings/`](bindings/) | Experimental [Python](bindings/python/README.md) (3.12+) and [Rust](bindings/rust/README.md) (1.85+) source bindings over `libjnt` |
| [`customary/`](customary/) | External scanner rules stored as data and embedded into the binary at build time |
| [`rust/`](rust/README.md) | In-progress native Rust engine migration (`joints-engine`, `joints-ffi`); Zig remains the default |
| [`research/`](research/README.md) & [`tool/`](tool/README.md) | Algebraic design ([`LANDSCAPE.md`](research/LANDSCAPE.md)), falsifiers, reproducible grammar pins ([`grammars.toml`](grammars.toml)), and validation harnesses |

## Overview

joints follows a bookmaking pipeline from grammar source to live, queryable
trees:

```text
grammar.json ──▶ press ──▶ folio / codex (mmap, BLAKE3-sealed)
                                │
  source bytes ──▶ grain + lex (irregex) ──▶ joint + spine (AVL)
                                                    │
                                    weave ──▶ quire / vellum ──▶ gloss (.scm)
                                                    │
                                       joints CLI  /  libjnt (ABI 2)
                                                          ├── Python binding
                                                          └── Rust binding
```

At mint time, **press** lowers a tree-sitter `grammar.json` into LALR(1) action
and goto tables, and **folio** seals them into a fixed-directory binary that
maps straight into memory with zero parsing on load. At parse time, **grain**
indexes line starts and indentation in 64-byte SIMD blocks, **lex** runs
state-directed longest-match scanning through `irregex`, and **joint** composes
LR stack effects along an AVL **spine** so an edit invalidates only the path
above the touched segment.

Trees live in a flat `u32`-indexed arena (**quire**) and can settle into a
balanced-parenthesis succinct encoding (**vellum**). When source is malformed,
joints never fabricates a fake root or `ERROR` node: it returns the completed
forest alongside exact deletion and supplied-token **scars**. Strict binding
calls require an accepted, sound, single-root parse with zero scars; diagnostic
calls keep the partial forest and repair evidence.

## Highlights

### Press, folio & queries

- **[Press](src/press/README.md) & [Folio](src/folio/README.md)** — Imports
  tree-sitter `grammar.json` files (preserving node and field names byte-for-
  byte so existing `.scm` queries carry over), computes DeRemer–Pennello
  LALR(1) tables, and packs them into an eight-aligned, 31-section,
  BLAKE3-sealed file. Loading validates the schema digest and every offset up
  front and allocates nothing; a **codex** bundles many languages into one file.
- **[Gloss](src/kernel/gloss/README.md)** — Compiles tree-sitter `.scm` queries
  ahead of time into integer symbol/field IDs, supertype membership sets, and
  compiled `irregex` predicates (`#eq?`, `#not-eq?`, `#any-of?`, `#match?`,
  `#not-match?`), with static reachability checks and an explicit policy
  (`refuse`, `admit`, or `deny`) for editor-specific directives like `#set!`.
- **[Lex](src/kernel/lex/README.md) & [`customary/`](customary/)** — Treats
  lexing as a state-directed anchored longest-match query over an `irregex`
  slate, replacing most per-language C external scanners with data-driven rules
  in `customary/` and shared stateful hands for indentation, delimiters, and
  layout.

### Incremental kernel, ABI & bindings

- **[Grain](src/kernel/grain/README.md), [Joint](src/kernel/joint/README.md),
  [Spine](src/kernel/spine/README.md) & [Weave](src/kernel/weave/README.md)** —
  Combines portable `@Vector(64, u8)` line-ruling sweeps with guarded
  stack-effect monoids in an AVL tree. `weave` owns an open document's text,
  spine, and tree together, re-minting only the affected window across edits.
- **[Quire](src/kernel/quire/README.md) &
  [Vellum](src/kernel/vellum/README.md)** — Represents live trees in two flat
  allocations (`nodes` and `kids`) with bounds-checked `u32` handles, and
  settles static trees into Sadakane–Navarro balanced-parenthesis words (~2.8
  bits/node for shape, `O(1)` depth and subtree size).
- **[C ABI](src/surface/abi/README.md), Python & Rust** — Exposes grammar banks,
  parsing, incremental weaves (`jnt_weave_*`), queries, node traversal, and
  repair scars through `libjnt` (ABI 2). The [Python](bindings/python/README.md)
  and [Rust](bindings/rust/README.md) bindings wrap immutable strict/diagnostic
  parses, queries, and checked handle lifetimes (incremental weaves are exposed
  through the CLI and C ABI today).
- **Status & consumer validation** — joints is experimental (`0.1.2`). Billy's
  [Regulator](https://github.com/The-Billy-Company/billy/tree/main/libs/tools/regulator)
  runs a pinned native compatibility leg against joints for Python linting, and
  a safe-Rust rewrite lives under [`rust/`](rust/README.md) while Zig remains
  the default runtime. Language coverage and query parity vary by grammar pin.

## Getting Started

### Build from source

Requires **Zig 0.16.0** and a sibling
[`irregex`](https://github.com/The-Billy-Company/irregex) checkout at
`../irregex` (pinned below to the commit used by Billy's native compatibility
gate):

```sh
git clone https://github.com/The-Billy-Company/irregex
git -C irregex checkout 508ad3158efc8346469427e18276f01790c17229
git clone https://github.com/The-Billy-Company/joints
cd joints
zig build
```

This installs `zig-out/bin/joints`, shared and static `libjnt` libraries under
`zig-out/lib`, and `zig-out/include/jnt.h`. Prebuilt native archives for Linux
x86_64 (tested on Ubuntu 24.04 / glibc 2.39) and macOS arm64 (tested on macOS
15) are published on
[GitHub Releases](https://github.com/The-Billy-Company/joints/releases); set
`JOINTS_LIB` (Python) or `JOINTS_LIB_DIR` (Rust) to point bindings at the
matching ABI 2 library.

### Parse and query

Use the committed JSON grammar fixture to mint a folio, parse a file, and run a
query:

```sh
mkdir -p .local/quickstart
./zig-out/bin/joints mint test/grammar/json.json -o .local/quickstart/json.folio
printf '%s\n' '{"answer": 42}' > .local/quickstart/example.json
./zig-out/bin/joints parse .local/quickstart/json.folio .local/quickstart/example.json --json
printf '%s\n' '(number) @value' > .local/quickstart/numbers.scm
./zig-out/bin/joints query .local/quickstart/json.folio .local/quickstart/numbers.scm .local/quickstart/example.json --captures
```

`mint` also bundles multiple grammars or folios into one codex
(`--language=NAME` selects a member). The CLI exposes eight verbs: `mint`,
`parse`, `amend` (`FROM..TO=TEXT` byte-offset edits), `query`, `grammar`, `lex`,
`state`, and `survey`. Note that a CLI parse with exit code `0` may still
contain repairs; inspect confidence/scars or use the strict binding API for CI
verdicts.

### Python and Rust bindings

From a built checkout, run Python directly against `zig-out/lib` (set
`JOINTS_LIB` when deploying outside the checkout):

```sh
PYTHONPATH="$PWD/bindings/python" python3 - <<'PYTHON'
from joints import Bank

with Bank(".local/quickstart/json.folio") as bank, bank.parser() as parser:
    with parser.parse(b"[1, 2, 3]") as tree:
        with parser.query("(number) @value") as query:
            for node in query.captures(tree).get("value", []):
                print(node.text, node.start_point)
PYTHON
```

The Rust crate finds `zig-out/lib` in this checkout and links `libjnt.a` by
default (set `JOINTS_LIB_DIR` externally, or `JOINTS_LINK_KIND=dynamic` for
shared linking):

```sh
cargo test --manifest-path bindings/rust/Cargo.toml
```

### Run checks

```sh
zig build check
zig build test
zig build idiom
python3 tool/roll.py
PYTHONPATH=bindings/python python3 -m unittest discover -s bindings/python/tests
cargo test --manifest-path bindings/rust/Cargo.toml
```

Core tests run against the committed JSON grammar. To fetch and validate the
broader pinned grammar corpus in [`grammars.toml`](grammars.toml):

```sh
python3 tool/grammars.py fetch
python3 tool/grammars.py verify
python3 tool/rung1.py
python3 tool/standing.py
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and the
[CI workflow](.github/workflows/ci.yml) for measurement provenance and release
gates.

## Ideas & Prior Art

joints builds on decades of parsing, automata, and succinct-data-structure
research. We owe the most to:

- **Tree-sitter & Lezer**: Tree-sitter's `grammar.json` IR, `.scm` query
  notation, and GLR conflict model (and `ast-grep`'s measurement that 98.898%
  of GLR stack nodes have a single predecessor); Lezer's flat tree buffer,
  opt-in GLR, and external-tokenizer context hashes.
- **Algebraic & incremental parsing**: Ghezzi & Mandrioli (TOPLAS 1979) on
  bidirectional incremental parsing; Wagner & Graham's 1998 incremental parsing
  thesis; Fischer (1975) and Mickunas & Schell (1978) on parallel LR
  stack-effect composition; DeRemer & Pennello LALR(1) lookaheads; Sijm (2021)
  on incremental GLR; and Yedidia & Chong's GPeg (SLE 2021) on logarithmic
  incremental parsing over grammar-as-data bytecode.
- **Data-parallel scanning & table compression**: Mytkowicz, Musuvathi &
  Schulte (ASPLOS 2014) on data-parallel FSMs via gather/shuffle; Ladner &
  Fischer (1980) and Hillis & Steele (1986) parallel prefix scans; Langdale &
  Lemire (`simdjson`, VLDB 2019) and Cameron et al. (Parabix) on vectorized
  structural indexing; Paige–Tarjan / Hopcroft partition refinement, Daciuk
  minimal DAFSAs, and `irregex`'s symbolic minterm alphabets.
- **Succinct trees, recovery & data-dependent scanners**: Sadakane & Navarro's
  range min-max succinct trees (SODA 2010); Hutchison's Squirrel (2026) and
  Pika (2020) error-recovery axioms; Afroozeh & Izmaylova's Iguana (CC 2016)
  and Jim, Mandelbaum & Walker (POPL 2010) on data-dependent grammars; and
  ANTLR's serialized ATN lessons on 32-bit tables and out-of-band binary files.

joints is part of The Billy Company's family built on
[irregex](https://github.com/The-Billy-Company/irregex), alongside
[gist](https://github.com/The-Billy-Company/gist),
[relate](https://github.com/The-Billy-Company/relate), and
[blast](https://github.com/The-Billy-Company/blast). See
[`research/LANDSCAPE.md`](research/LANDSCAPE.md) and [`NOTICE`](NOTICE) for
full citations and provenance.

## License

Apache-2.0; see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).
