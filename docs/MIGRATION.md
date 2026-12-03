# Migration notes

## From Hermes / Claude / dotagents

| Old | New | Action |
|-----|-----|--------|
| Hermes MEMORY.md | AGENTS.md + Continual Learning | Do not copy secrets |
| Hermes skills bulk | Curated ~/.cursor/skills | Only pucpr-canvas migrated |
| Claude ponytail | ~/.cursor/rules/ponytail.mdc | Done |
| dotagents | cursor-kit | This repo |
| Mafioso harness | ARCHIVED | Not migrated |
| MedOS | REMOVED | Never migrate |

## Windows setup checklist

1. Global `~/.cursor/mcp.json` (3 servers)
2. Global `~/.cursor/hooks.json`
3. Reload Cursor
4. `scripts/install.ps1` per project

## Upgrading an existing install

The session hook is now `checkpoint-session.py`; its `CLAUDE_DISABLED_HOOKS` key is `checkpoint-session`.

Cleaned by sync (exact names only; the merge scripts keep a `LEGACY` list of them for this):

- `scripts/sync-claude.sh` / `scripts/sync-all.sh`: `merge-claude-settings.py` drops the old session, output-filter and compress hooks from every event of `~/.claude/settings.json` (other hooks, even in the same group, stay), and `scripts/sync-claude.sh` deletes their three scripts from `~/.claude/hooks`.
- `scripts/sync-hooks.sh` / `.ps1`: `merge-hooks-json.py` does the same for `~/.cursor/hooks.json`, and the sync deletes the scripts from `~/.cursor/hooks`.
- `scripts/sync-rules.sh` / `.ps1` delete `~/.cursor/rules/token-engine.mdc`. `scripts/sync-all.sh` does not run `sync-rules`, so run it once if you use the global Cursor rules.

Stays manual:

- The `token-engine` MCP server: `claude mcp remove --scope user token-engine`, and delete its entry from `~/.cursor/mcp.json` (and from the Codex and Gemini configs if you added it there). Sync adds MCP servers and never removes one (the only replacement is an old HTTP `ai-memory` entry).
- `skills/digest-files/scripts/digest.sh` no longer looks for `markitdown` in the token-engine venv: put `markitdown` on `PATH` or set `$MARKITDOWN`.

## Deprecation

- `~/.agents/skills/` — deprecated, use ~/.cursor/skills
