# Troubleshooting

## Hooks not firing

- Check Cursor Settings → Hooks tab
- Prefer global hooks from this kit (`scripts/sync-hooks.sh` / `scripts/sync-hooks.ps1`)
- On Windows, paths in `~/.cursor/hooks.json` may need to be absolute
- Restart Cursor after editing hooks.json

## Checkpoint empty on continue

- Agent must set `task` and `next_action` in checkpoint.json
- Hooks only auto-track `files`
- Run once: write `.claude/state/checkpoint.json` with a concrete `task` + `next_action`

## Notion MCP OAuth

- First connect prompts browser login
- Ensure Notion integration has workspace access

## Continual Learning not updating AGENTS.md

- Plugin must be enabled
- Needs min turns/minutes before stop hook triggers
- Check `.cursor/hooks/state/continual-learning-index.json` (or legacy `continual-learning.json`)

## Local plugin cursor-kit not loading / skills missing

- Check Cursor Plugins log for:
  `loadUserLocalPlugin cursor-kit rejected: symlink target … is outside …/plugins/local`
- Fix: real directory under `~/.cursor/plugins/local/cursor-kit` (rsync or clone in-place). See [01-installation](01-installation.md) §4.
- Fallback (desktop only): `~/.cursor/skills/setup-project` + `setup-pucpr` symlinks still work without the plugin.
- Reload Window after fixing. Projects/Cloud: laptop skills do not appear unless environment install copies them.

## Secrets in memory

- Rotate key immediately
- Remove from AGENTS.md/checkpoint (and purge ai-memory wiki if captured)
- memory-security rule prevents re-storage

## ai-memory companion

- Server down: `curl http://127.0.0.1:49374/mcp` should return `405`. If connection refused, check LaunchAgent / run `~/Applications/ai-memory/ai-memory serve`
- MCP missing: `ai-memory install-mcp --client cursor --apply` then Reload MCP
- Hooks wiped after `sync-hooks`: kit sync is merge-safe on current tree — upgrade kit and re-run `./scripts/sync-hooks.sh`; if still missing, `ai-memory install-hooks --agent cursor --apply` via the **real** binary path (not a stale symlink)
- Docs: [tools/10-ai-memory.md](tools/10-ai-memory.md) · skill `/setup-ai-memory`

