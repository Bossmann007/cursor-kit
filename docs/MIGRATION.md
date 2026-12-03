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
4. `install.ps1` per project

## Upgrading an existing install

- The session hook is now `checkpoint-session.py`; its `CLAUDE_DISABLED_HOOKS` key is `checkpoint-session`.
- Sync only adds: hooks and MCP servers the kit dropped stay in `~/.claude/settings.json`, `~/.cursor/hooks.json` and the client MCP configs until you remove them (`claude mcp remove <name>`, or edit the file). Delete the stale scripts under `~/.claude/hooks` and `~/.cursor/hooks` too.

## Deprecation

- `~/.agents/skills/` — deprecated, use ~/.cursor/skills
