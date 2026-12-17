# Commands

```text
i18n-ai [-v | -vv] [--version] [COMMAND]
```

`-v` shows the steps, `-vv` everything, including the HTTP requests. `i18n-ai` alone, at a
terminal, opens the TUI, as `i18n-ai tui` does. Elsewhere it shows this help.

## `i18n-ai tui`

A full-screen form for a generation: the tree, its targets and where they go, the provider, its
model and key. `Ctrl+R` plans it: each file in each locale, a cell, a row or a column of which
turns off (`Space`, `r`, `c`). `Ctrl+R` again runs it, each cell live, retries included, then
shows its receipt and the `generate` command that repeats it; `b` goes back, `q` quits, `Ctrl+P`
opens the palette (`>` commands, `@` locales, `#` files). See [Getting started](../guide/getting-started.md).

## `i18n-ai shell`

Every command at a prompt, without its `i18n-ai` prefix, run in this process so each starts at
once: `scan locales/en -t fr`, then `generate locales/en -t fr --dry-run`. `Tab` completes the
commands, their options and an option's choices, with their help beside them, and the values
after them: paths, locale codes with their names (`-t fr,d` completes the last one), presets,
providers, and after `-m openai:` the provider's models (its recommended ones when its API cannot
be reached). `→` takes the grey suggestion from history. `help` lists the commands (`help generate` for one), `clear` clears the
screen, `exit` or `Ctrl+D` leaves, `Ctrl+C` clears the line. A command that fails ends, not the
shell. History is kept in i18n-ai's state directory (`shell_history`). It needs a terminal.

## `i18n-ai scan [PATH]`

The precheck alone: the tree, its source files and whether each qualifies, and what each target
needs. Nothing is sent to a model. With no `PATH`, the tree is where the project's
[preset](../guide/frameworks.md) finds its locales, else the project's only locale tree.

| Option | |
|---|---|
| `-t, --target` | A locale to plan for; repeat it, or separate with commas. |
| `-s, --source` | The source locale, when the tree has several. |
| `-o, --output` | Where the targets go. Default: beside the source. |
| `--include`, `--exclude` | Globs over the source's file names; repeat them. |
| `-f, --format` | `json`, `yaml`, `arb`, `po` or `xliff`: read only that format's files, when the tree mixes several. |
| `--preset` | The project's i18n library, in place of the one detected: where its locales are, and the format read when they mix several, the others named as left alone. |

## `i18n-ai generate [PATH]`

The precheck, then the generation. With no `PATH`, the tree is found as `scan` finds it. At a
terminal, the tree (the preset's first), a missing target, source (when the tree cannot tell
it), model or API key is asked for; see [Getting started](../guide/getting-started.md).

| Option | |
|---|---|
| `-t, --target` | A locale to generate; repeat it, or separate with commas. Asked for when missing. |
| `-m, --model` | `provider:model`. Default: `I18N_AI_MODEL`. |
| `-s, --source` | The source locale, when the tree has several (default `en`, or the only one). |
| `-o, --output` | Where the targets go. Default: beside the source. |
| `-c, --context` | What the website is, to set the tone and vocabulary. |
| `--include`, `--exclude` | Globs over the source's file names; repeat them. |
| `-f, --format` | `json`, `yaml`, `arb`, `po` or `xliff`: read only that format's files, when the tree mixes several. |
| `--preset` | The project's i18n library, in place of the one detected. |
| `--overwrite` | Translate every message again, instead of keeping the good existing ones. |
| `--strict` | Write no file that has a message which kept failing the rules. |
| `--no-classify` | Skip the model's check that each file is a locale document. |
| `--batch-size` | Messages per call to the model (40). |
| `--concurrency` | Calls to the model at once, across all agents (8). |
| `--max-attempts` | Attempts per message before it falls back to its source (3, at most 10). |
| `--temperature` | The model's temperature; the provider's default if unset. |
| `-y, --yes` | Skip the confirmations, installing the provider's package if needed. |
| `--dry-run` | Stop after the precheck. |
| `--no-input` | Ask nothing: a missing target, or a tree no preset finds, is an error. Implied on CI and when piped. |

## `i18n-ai presets`

Every preset: its library, the packages and files it is detected from, where it keeps its
locales, their format and placeholders. The one the working directory uses is marked, and said
with where its locales are. See [Your framework](../guide/frameworks.md).

## `i18n-ai history [--limit N]`

The runs made in the working directory, newest first: when, generation or retry, the targets
and the model, what became of the files, the messages translated, the fallbacks left and how
long it took. Every run is kept, from the commands, the shell or the TUI; a `--dry-run` runs
nothing and is not. `--limit` (`-n`) shows that many (20). The runs are kept in the state
directory, under `runs/`, the last 200 per project.

## `i18n-ai providers`

| Command | |
|---|---|
| `providers list` | Every provider LangChain knows, its package, whether it is installed, and its API key's variable and where that key comes from. |
| `providers models PROVIDER` | The provider's models, from its API, the recommended first, then the newest. Exit 2, with the reason, when the list cannot be read (no key, no network). |
| `providers check MODEL` | A model's provider and package, and whether it is installed (exit 1 if not). |
| `providers install PROVIDER` | Install a provider's package, unless it is there. |

## `i18n-ai auth`

| Command | |
|---|---|
| `auth login [PROVIDER]` | Save the provider's API key in the system keyring. The key is asked for, hidden, or read from stdin when piped. Exit 2 when there is no keyring, the provider takes no key, or no key was given. |
| `auth logout [PROVIDER]` | Remove the provider's key from the system keyring; `--all` removes every provider's. |
| `auth status` | The system keyring, and for each provider where its key comes from: the environment, the `.env`, or the keyring. Never the keys. |

At a terminal, a missing provider is asked for. A key is looked up in the environment, then the
`.env`, then the keyring, and the first found wins.

## Exit codes

| Code | |
|---|---|
| 0 | Done. |
| 1 | Something was not written: a file failed or was refused (`--strict`), nothing qualified, or you declined. |
| 2 | A refusal, with one `error:` line: no tree, an unknown source, preset or provider, a target that is the source, invalid settings. |
| 130 | Interrupted. |

## Environment

| Variable | |
|---|---|
| `I18N_AI_MODEL` | The default `--model`. |
| `I18N_AI_BATCH_SIZE`, `I18N_AI_CONCURRENCY`, `I18N_AI_MAX_ATTEMPTS` | The defaults of those options. |
| `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `OLLAMA_HOST`, … | The provider's own settings. A key set here wins over the one in the keyring. |
| `PYTHON_KEYRING_BACKEND` | `keyring`'s own: the keyring to use, e.g. `keyring.backends.fail.Keyring` for none. |
| `I18N_AI_STATE_DIR` | Where the interactive mode remembers its answers, the runs are kept (`runs/`), and the full-screen app its theme (`tui.json`). Default: `~/.local/state/i18n-ai`, `~/Library/Application Support/i18n-ai` or `%LOCALAPPDATA%\i18n-ai`. |
| `I18N_AI_THEME` | The full-screen app's theme for this session: `dark` or `light`. Default: the one picked last in its palette, else `dark`. |
| `CI` | When true, nothing is asked, as with `--no-input`. |

A `.env` in the working directory is read first, without overriding the environment.
