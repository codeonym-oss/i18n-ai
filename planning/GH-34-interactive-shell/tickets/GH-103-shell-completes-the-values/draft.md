# Shell: complete locales, paths, presets and models

Part of #34.

## Problem

The shell completes commands and options, but not what goes after them: a locale code, a tree path, a preset or a
`provider:model` spec still has to be known and typed exactly.

## The change

The shell's completer offers, by parameter (decision 002): locale codes with their names after `--target` and
`--source` (the tree's locales first, then CLDR's); directories and files for paths; preset names after
`--preset`; provider names, then the provider's models after `provider:`. Sources run off the typing thread and
are cached for the session; a failing source yields nothing.

## Done when

- [ ] `generate -t f` offers `fr` with "French"; `-t fr,d` offers `de` after the comma.
- [ ] `scan ex` offers `examples/`; `--preset i1` offers `i18next`.
- [ ] `--model op` offers `openai:`; `--model openai:` offers its models when the key is set, nothing otherwise.
