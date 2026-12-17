# 003: The Settings page shows the run defaults and where they come from, and picks the theme

**Date:** 2026-12-17 (grilling, self-answered; the person delegated every choice: "build them autonously, do griling yourself")

**Question:** what is on the Settings page?

**Decision:**

- **The generation defaults** (model, batch size, concurrency, attempts): each value and where it comes from
  (`I18N_AI_MODEL` in the environment, the project's `.env`, or i18n-ai's default). Read-only: they are set in the
  environment or `.env`, and the page says so.
- **The theme:** dark or light (decision 002).
- **Where i18n-ai keeps things:** the state directory, with what is in it (answers, runs, shell history).

- **Why:** the defaults are invisible today until a run uses them; showing their source answers "why this model?".
- **Not chosen:** editing the defaults from the page (it would write the person's `.env`, a file they own and
  may commit).
