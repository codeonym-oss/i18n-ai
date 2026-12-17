# Shell: complete locales, paths, presets and models (impl)

## Read first

- `src/i18n_ai/cli/shell/completer.py`: `ShellCompleter.values(param, current)`, today the enum choices only.
- `src/i18n_ai/cli/common/runner.py`: `valid_settings()`, `Bootstrap(settings, console)`.
- Queries: `ListLocalesQuery` (`LocaleView.code/name`), `ListPresetsQuery` (`PresetView.name/library`),
  `ListProvidersQuery` (`ProviderView.name/installed/key_set`), `ListModelsQuery(provider)` (`ModelsView.models`).
- Parameter names: `targets`, `source` (locales); `path`, `output` (paths); `preset`; `model`; `provider`.

## Design

- `cli/shell/values.py` (no prompt_toolkit): `Values`, the sources. Each fetch builds a `Bootstrap` and sends one
  query (`asyncio.run`, in the completer's thread), and is cached for the session: `locales()`, `presets()`,
  `providers()`, `models(provider)`. A failing fetch returns `()` and is cached too. `paths(typed)` reads the file
  system each time (it changes).
- `ShellCompleter(root, values)`: `values(param, current)` dispatches by `param.name`; enum choices stay first.
  Locales complete the part after the last comma; a model completes `provider:` first, then
  `provider:model` after the colon.
- `handlers/shell.py` passes `Values(valid_settings())`.

## Steps

1. `Values` with an injected `send` (the mediator call) so tests run without the network: locales, presets,
   providers, models, cached; a raising source gives `()`. → check: `test_cli_shell.py::test_values_*` with a fake
   `send`.
2. `paths(typed)`: entries of the typed directory starting with the typed name, directories with a trailing `/`,
   hidden ones only when the name starts with `.`; quoted when they hold a space. → check: tests in `tmp_path`.
3. Completer dispatch: `-t f` → `fr` (meta "French"), `-t fr,d` → `fr,de`, `--source e`, `scan ex` →
   `examples/`, `--preset i1` → `i18next`, `--model op` → `openai:`, `--model openai:` → its models,
   `providers install ol` → `ollama`, `auth login an` → `anthropic`. → check: completer tests with a fake `Values`.
4. Wire `Values` in `handlers/shell.py`. → check: the pty check by hand (`generate -t <Tab>`).
5. Docs: the shell paragraph in `docs/reference/commands.md` names the values. → check: sphinx `-W`.

## Tests

`Values` with a fake `send`; the completer with a fake `Values` (a small class with the same methods); paths in
`tmp_path`.

## Risks

- A slow provider API on `--model openai:`: the completer runs in its own thread (`ThreadedCompleter`), so typing
  goes on; the result is cached, so the wait happens once.
- `Bootstrap` per fetch: four or five per session, each a container build; measured by hand in the pty check.
