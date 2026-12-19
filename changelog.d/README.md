# Changelog fragments

One file per change, written when the change lands rather than at release time.
[`towncrier.toml`](../towncrier.toml) folds these fragments into
[`CHANGELOG.md`](../CHANGELOG.md) on release, matching the convention across
`irregex`, `gist`, `relate`, and `blast`.

## Filename

```text
+<a-sentence-in-kebab-case>.<type>.md
```

- **Stem**: a lowercase sentence with hyphens for spaces and no punctuation.
- **Type**: one of `note`, `added`, `changed`, `deprecated`, `removed`,
  `fixed`, or `security`.

## Writing a fragment

Write prose, not a bullet list. State what was wrong, what the rule is now, and
the measured numbers with the run or date they came from. A fragment that only
names touched files duplicates `git log`; this directory is where the *argument*
for a change survives.

Include what the change costs — and where it regresses — in the same paragraph
as the win. When a bug lasted because an instrument lied, name the instrument
and what it reported; that is usually the hardest detail to reconstruct later.
