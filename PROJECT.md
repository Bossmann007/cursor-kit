# PROJECT.md

Project brain — cursor-kit (Enzo Bossmann working configuration).

## Stack

- Markdown skills and rules, Python hooks, shell/PowerShell installers
- Runtime: Claude Code (primary), Cursor, Codex, Gemini

## Commands

```bash
scripts/verify      # the check: tests, skill-lint, text-lint, secret scan (exit 0 = healthy)
./sync-all.sh       # install into Claude Code, Cursor, Codex (TOOLS=... to choose)
./install.sh /ABS/PATH/TO/repo   # per-repo scaffold
```

## Decisions

| Date | Decision | Rationale |
|------|----------|-----------|
| 2026-08-29 | superpowers default; ralph-loop optional; skip OMH | DECISIONS.md Phase 7 |
| 2026-08-29 | Checkpoints in `.claude/state/checkpoint.json` (hooks migrate the legacy dir) | Episodic memory without Obsidian |
| 2026-09-12 | Ship rules + hooks.json in plugin | Make kit usable as Enzo working config without machine-only copies |
| 2026-09-17 | Add native `verification-planning` + `simplify`; wire into setup-* | Digest peer skill *form* (Akita/Osmani); not vendored third-party copies |
| 2026-09-17 | Drop unused env skills; ship `blindspot-pass` in plugin only | User never used them |
| 2026-09-18 | ai-memory as opt-in companion; kit layers stay episodic SoT; merge-safe sync-hooks | Steal form (wiki/handoff/MCP); keep AGENTS/PROJECT/checkpoint |

## Known issues

- Public packaging still young
- Parallel dispatch relies on prompt discipline, not file-lock runtime

## Current work

See `.claude/state/checkpoint.json` for live task state.
