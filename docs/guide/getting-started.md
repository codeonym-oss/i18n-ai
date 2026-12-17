# Getting started

## Install

```sh
uv tool install i18n-ai          # or: pipx install i18n-ai
i18n-ai --version
```

i18n-ai needs Python 3.12 or later. A provider's LangChain package (`langchain-openai`,
`langchain-anthropic`, …) is not installed with it: i18n-ai installs the one your model needs the
first time you use it, into its own environment, after asking. See [Providers](providers.md).

## Just run it

In your project, run `i18n-ai` alone. At a terminal it opens full screen, on **Home**:

![Home in the i18next example: four figures, the coverage heatmap, the recent runs and the fallbacks' banner](tui.svg)

Home shows the locale tree you ran last, else the one your i18n library keeps (see
[Your framework](frameworks.md)), else the first found: how much of it is translated, its source's messages,
the fallbacks it holds (messages left in their source text) and its last run: how long it took,
when, and a bar per recent run of the messages it translated. Under them, a cell per locale and
file, shaded by the share of its messages translated, **◐** marking those with fallbacks; beside
it, the last five runs on the tree. When there are fallbacks, a banner leads to their review.

The sidebar has three sections: **Home** (`Ctrl+O`), **Run** (`Ctrl+N`) and **Review** (`v`),
where the fallbacks are edited, retried or accepted; `b` leaves it for the section you came from.
Under **Manage**, **Providers** lists every provider with its package and its API key, and the
highlighted one's models: `i` installs it, `k` saves a key in the system keyring, `x` removes it. **History** lists the
runs made in the project, newest first, with the highlighted one's files and what became of each;
Home's **Recent runs** card leads there. **Settings** shows the run defaults (model, batch size,
concurrency, attempts), each with where it came from (the environment, the project's `.env`, or
i18n-ai's default) and the `I18N_AI_*` variable that sets it; the theme, to pick; and the
directory where i18n-ai keeps what it remembers.
A project with several trees has a switcher at the top right: it picks the tree Home, the review
and a new run are on; a run going keeps its own.

**Run** sets up a run in three steps, on the tree Home shows: **Tree** (the tree, its source when
the tree cannot tell it, where the new locales go), **Targets** and **Model**. It opens on
Targets, with your last answers filled in; on Tree when no tree was found (type its path) or
the tree cannot tell its source. A step's chip at the top opens it, **Continue** the
next one, `Esc` the previous one.

Targets shows the locales as cards: each says its direction and what a run would do, how much is
translated for a locale already in the tree, how many messages a new one needs. The ones in the
tree come first, picked. `/` searches every CLDR locale, the chips above narrow the cards to
those in the tree, those written right to left or those picked, and `Space` or a click picks a
card. Model lists the providers with the ones ready to use first, and reads the chosen
provider's model list from its API, the recommended models first. A field waits until what it
depends on is set: the model for its provider, the targets for their tree. A missing API key is
asked for, hidden, and used for that run; it is saved in the system keyring only if you tick the
box. Beside the steps, **This run** shows the locales picked, how many files, locales and
messages the run covers, and the model.

`Ctrl+R` plans it from any step; when something is missing, it opens the step that lacks it. It
plans after asking to install the provider's package if it is missing. The plan
shows each file in each locale, before anything is sent to a model:

![The plan of a run, one cell turned off](tui-plan.svg)

A cell is **new** (no target file yet) or **fill** (a target exists) with the messages it will
translate, **up to date** when there is nothing to translate, or **off**. Its strip is the file's
messages: the ones to translate, the recorded fallbacks among them, and the ones kept. The arrows
move between cells; `Space` turns the cell off or on, `r` its whole row (a file), `c` its whole
column (a locale). The inspector shows the cell you are on: its counts, the file it writes, and its
recorded fallbacks. Under the grid, the files left out with their reason; the run bar totals the
messages, the agents and the calls to the model of the cells on.

`Ctrl+R` again runs it: no other question. The run screen keeps the plan's grid, and each cell
follows its file and locale live: waiting, translating, **retry 2/3** when the model's answer
broke a rule and goes back to it, then written, partial (with fallbacks: messages left in their
source text), failed or ignored. Above it, the progress in messages, with the jobs, the retries,
the partial and failed jobs, the time so far, and, once a job has ended, the time left and the
messages a minute at the pace of the last minute; beside it, every event as it comes, each
fallback with its reason and each warning under its file, and `p` keeps only the problems. A
partial or failed file, a file the model left out, and the end pop up. `Ctrl+C` stops the run:
what is written stays.

![A run under way: one file retrying, one partial](tui-run.svg)

At the end the screen is the receipt: the files written, the messages translated, the fallbacks
and the failures, and the one-line command that repeats the run without the setup (`y` asks your terminal to copy
it). A file turned off is an `--exclude` in that command, a locale turned off is not among its
targets; single cells have no option of their own, so the receipt says when the command runs them too.
`b` goes back, `q` quits. `i18n-ai tui` opens it too.

`Ctrl+P` opens the palette: the commands, the tree's locales and its files, each with its key.
`>` keeps the commands, `@` the locales and `#` the files; the rest is searched. A locale starts a
run into it, a file shows its coverage on Home.
**Theme: light** (or dark) there, or the theme on **Settings**, switches the colours, and i18n-ai
remembers the choice;
`I18N_AI_THEME` picks one for a session.

The review lists the tree's fallbacks; beside the list, the one under the cursor: its source, the
model's last attempt with the rules it broke, its text in the file now, and the same message in
the tree's other locales. `e` goes into the editor: `Enter` checks the text, writes it only when it
keeps to the rules and moves on to the next fallback, and `Esc` comes back to the list. `Space`
marks fallbacks; `r` translates the marked ones (or the one under the cursor) again with the
setup's model, and `a` accepts them as they are.

### The prompts

`i18n-ai generate` at a terminal asks for what it was not told, one question at a time:

```text
? Which locale tree?          » public/locales  [directory: en, fr]
? Which locales to generate?  (type to search, space to pick)  ● fr — French · in the tree
? Where do the new locales go? » Beside the source (public/locales)
? Which provider?             » openai  (key set, installed)
? Which openai model?         » gpt-4.1-mini  · recommended
```

Then comes the precheck and the go-ahead, as below, and at the end the one-line command that
repeats the run without a question.

Only what a run is not told is asked: `i18n-ai generate locales/en -t fr` asks for the model
alone, and not even that when `I18N_AI_MODEL` is set. The answers are remembered per project and
offered as the defaults next time. Nothing is asked with `--no-input`, on CI (`CI=true`), or when
the input or output is not a terminal: a missing path or target is then an error, as in a script.

### The shell

`i18n-ai shell` runs the commands at a prompt, with `Tab` completion and history, for when you
run several in a row:

```text
i18n-ai> scan locales/en -t fr
i18n-ai> generate locales/en -t fr --dry-run
i18n-ai> exit
```

## Credentials

The provider reads its key from its usual environment variable: `OPENAI_API_KEY`,
`ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`, `MISTRAL_API_KEY`, `GROQ_API_KEY`… A `.env` in the
working directory is read too, without overriding the environment:

```sh
# .env
OPENAI_API_KEY=sk-...
I18N_AI_MODEL=openai:gpt-4.1-mini
```

Or keep the key in the system keyring (the macOS Keychain, the Windows Credential Manager, or
the Secret Service of GNOME Keyring and KWallet on Linux), once for every project, instead of a
`.env` that is easy to commit by mistake:

```sh
i18n-ai auth login openai                          # asked for, hidden
printenv OPENAI_API_KEY | i18n-ai auth login openai  # or read from stdin
i18n-ai auth status                                # where each provider's key comes from
i18n-ai auth logout openai                         # or --all
```

A key is looked up in the environment, then the `.env`, then the keyring: the first found wins,
and `auth status` tells which. It is saved as service `i18n-ai`, user `OPENAI_API_KEY`. Where
there is no keyring (a headless box), `auth login` says so and nothing is written: keep the key
in the environment or the `.env`.

A local model through [Ollama](https://ollama.com) needs no key: `ollama pull qwen2.5:7b`, then
`-m ollama:qwen2.5:7b`.

## The precheck

Point `scan` at the source locale, and name the targets:

```sh
i18n-ai scan locales/en -t fr,ar
```

It shows the layout it found, the source locale and the other existing ones, every source file
and whether it qualifies (an object of mostly text, not configuration or data), and for each
target the files it will write and how many messages need translating. Nothing is sent to a
model.

## The generation

```sh
i18n-ai generate locales/en -t fr,ar -m openai:gpt-4.1-mini -c "An online bookshop"
```

`generate` runs the same precheck, then asks before installing the provider's package if it is
missing, and before translating. `-y` skips both questions; `--dry-run` stops after the
precheck.

Each file is written as soon as its agent finishes, the way its source is written. The table at the
end tells, for each file and locale, what was written, how many messages were translated or
kept, and any message that kept failing the rules (it keeps its source text, and is listed).

`-c, --context` tells the model what the website is, which sets its tone and vocabulary. It is
worth one sentence.

## Run it again

A second run translates only what is missing or broken: the existing translations that pass the
rules are kept. `--overwrite` translates everything again.
