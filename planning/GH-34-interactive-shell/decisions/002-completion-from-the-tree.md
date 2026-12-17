# 002: Completion walks the command tree, then knows i18n-ai's own values

**Date:** 2026-12-17 (grilling, self-answered; the person delegated every choice: "build them autonously, do griling yourself")

**Question:** what does Tab complete, and where do the values come from?

**Decision:** **commands, options and choices come from walking the Click tree; the values come from i18n-ai's
own queries, by the parameter's name.**

| Parameter | Completes | From |
|---|---|---|
| `--target`, `--source` | locale codes, with their names | the tree's locales first, then CLDR's |
| `PATH`, `--output` | directories and files | the file system, relative to the working directory |
| `--preset` | preset names | `ListPresetsQuery` |
| `--model`, `providers check MODEL` | `provider:model` | `ListProvidersQuery`, then `ListModelsQuery` after the colon |
| `provider` arguments | provider names | `ListProvidersQuery` |

- Completion runs in a background thread (`ThreadedCompleter`), and each source is cached for the session, so
  typing never waits on the disk or a provider twice. A source that fails yields nothing: completion never shows an
  error.
- A model list needs the provider's key or a local server; when it cannot be read, only the `provider:` part
  completes.

- **Why:** the values are what makes a shell faster than typing the command; the issue names exactly these four.
- **Not chosen:** commands and options only (the issue asks for the values); a static list of models (they change
  every month).
