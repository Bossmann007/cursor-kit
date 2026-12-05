# AGENTS.md — cursor-kit

What neither checks nor the repo files already say; paths, links, stale names and text budgets fail `scripts/verify` instead.

## Learned User Preferences

- Prefer `/setup-project` for new or existing repos on this stack
- `/setup-project` locked decisions: A2 (per-repo + global repair if broken), B3 (existing or new — ask), interview depth 1 minimal vs 2 completo — ask; ship as plugin inside cursor-kit
- Prefer `/poteto-mode` for non-trivial kit packaging/architecture work
- Human-facing kit docs may be PT; pasteable prompts stay English
- New kit skills should be prompt-driven orchestrators (compose existing skills/templates), not monoliths; draft SKILL.md for approval before running setup against real repos
- Borrow *form* (onboarding, playbooks, quality gates) from peer toolkits as native skills, never verbatim third-party SKILL.md; wire into `setup-project` / `setup-pucpr`; keep the stack's own advantages
- Quality gates are first-class: measure-only vs autofix stay separate; `/setup-project` depth 2 may offer measure-only gates and optional ai-memory companion
- Long-horizon memory: optional **ai-memory** companion (`/setup-ai-memory`); kit AGENTS/PROJECT/checkpoint stay authoritative for prefs/decisions/live task
- Prefer impartial 0–100 rankings when comparing this stack to peer toolkits; do not self-favor

## Learned Workspace Facts

- pstack is a usage companion: its skills stay in the pstack plugin, never vendored into the kit (then `/setup-pstack`)
- The kit ships only the Claude Code plugin (`.claude-plugin/`); the Cursor and Codex manifests were dropped 2026-12-03 because Enzo no longer uses the kit there
- Course folders default under `~/PUCPR`; academic setup is composed via `setup-pucpr` (does not replace `/setup-project`)
- Matt `/teach` (mission/lessons workspace) and pstack `/teach` (code explain via how/why) are different skills — do not conflate in wiring

## Agent skills

### Issue tracker

GitHub Issues via the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Domain docs

Single-context: `CONTEXT.md` and `docs/adr/` at the root. See `docs/agents/domain.md`.

<!-- ai-memory:profile:start -->
## Usual choices (ai-memory profile)

Written by `ai-memory profile apply` from the user's cross-project profile. Change the profile (`ai-memory profile show` / `forget`) and re-run the command instead of editing this block. Everything else in this file takes precedence.

- [javascript] JavaScript is one of the stacks this user usually works in. (`profile/stack/javascript.md`)
- `## Agent skills` block in existing `AGENTS.md` or `CLAUDE.md` (never create the other when one exists; (`profile/habits/agent-skills-block-in-existing-agents-md-or-claude-md-never.md`)
- Never store secrets (`profile/habits/never-store-secrets.md`)
<!-- ai-memory:profile:end -->
