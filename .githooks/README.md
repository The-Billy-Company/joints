# Git hooks

Checked-in Git hooks for this repository. Enable them for your clone with:

```sh
git config core.hooksPath .githooks
```

## `pre-push`

Runs two checks against the committed bytes being pushed (not the working tree):

- **Markdown discipline**: Archives changed `*.md` files with
  [`.markdownlint-cli2.jsonc`](../.markdownlint-cli2.jsonc) and runs
  `markdownlint-cli2@0.23.1` via `npx`.
- **Press verdicts**: Runs `python3 tool/abide.py --base <base>` so table-press
  changes still abide by the hand verdicts in
  [`research/collate/`](../research/collate/README.md).
