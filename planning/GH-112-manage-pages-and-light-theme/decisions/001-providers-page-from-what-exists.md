# 001: The Providers page does in the TUI what `providers` and `auth` do, with nothing new underneath

**Date:** 2026-12-17 (grilling, self-answered; the person delegated every choice: "build them autonously, do griling yourself")

**Question:** what does the sidebar's Providers page show and let you do?

**Decision:** **a table of every provider (`ListProvidersQuery`): its package installed or not, its key and where it
comes from; and for the one under the cursor, its models (`ListModelsQuery`) and three actions: install it
(`InstallProviderCommand`), give it a key (`SetProviderKeyCommand`, saved to the keyring), remove its key
(`RemoveProviderKeyCommand`).**

- The key is typed in a password field and never shown back; removing asks first.
- Installing runs in a worker with the page's status line saying so; a failure is a notice, as the setup's are.

- **Why:** the setup wizard already installs and takes keys, one provider at a time and mid-run; the page is where
  you manage them before. Every action exists as a command, so the page is UI alone.
- **Not chosen:** choosing a default model here (that is `I18N_AI_MODEL` or the setup's remembered answer; a third
  place would contradict them).
