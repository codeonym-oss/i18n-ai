# 002: The palette and the Settings page pick the theme the same way

**Date:** 2026-12-17 (ticket pass, self-answered)

**Question:** the palette toggles the theme (#114); the Settings page lists dark and light. Two code paths?

**Decision:** the app gets one `use_theme(name)` that switches and remembers; the palette's toggle calls it with
the other theme, the page with the one picked. The page shows the current theme marked, and follows a switch made
from the palette.

- **Why:** one place switches and saves, so the two can never disagree about what is remembered.
