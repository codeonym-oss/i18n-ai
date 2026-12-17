# 002: A run keeps its tree's root, and Home lists the runs on its tree

**Date:** 2026-12-17 (building; self-answered, the person delegated every choice)

**Question:** Home shows one tree, so its runs are those made on it. #107 records the tree's path as the command
gave it: `locales/en` from `i18n-ai generate locales/en`, `locales` from the TUI's setup. Both name the same tree.
How does Home tell a run is on its tree?

**Decision:** **a run records the tree's root as the scan found it** (`LocaleTree.root`), in both the generation
and the retry; Home keeps the runs whose root resolves to its scan's `root`. The history is the project's (the
working directory's), so a relative root resolves the same for the CLI and the TUI.

- **Why:** the root is what every path into the tree comes down to; matching the paths given would split one tree's
  runs by how it was named.
- **Not chosen:** matching in Home by trying both the path and its parent (guesses at layouts); recording the
  resolved absolute path (a resolve in the application layer, for nothing the project's history needs).
- **Changes the story's decision 003** (what a run keeps): `tree` is the root, not the path given. The runs recorded
  before this read as before; those named by their source folder are not on Home's tree, which costs their trend only.
