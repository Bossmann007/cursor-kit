# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `docs/video/direcao-animacao.md`: direction guide for `apresentacao-animada` (principles, seven-step flow, prompts, 3D facts, tools, every source link), pointed to from the skill; the correction template now lives in its `pedido.md`.
- `NOTICE.md` crediting pstack (MIT), and section C of `principles`: the 24 pstack principles in our words, with `→ principle-x` pointers from part A to the full rule.

### Changed

- `scripts/skill-lint.py`: a changed skill whose only diff against the base ref is the frontmatter `disable-model-invocation` line is exempt from the gate (still reported), so flipping the flag no longer forces a rewrite.

### Removed

- `skills/simplify` was cut in favor of the built-in `/simplify` (decision of 2026-12-05); its `simplify-positive` parity case is deleted, so free-text routing to `/simplify` is no longer tested.
- `evals/parity/simplify/negative`: graded only the built-in /simplify routing, not a kit contract.

## [0.3.1] - 2026-12-05

Covers everything since 0.3.0 (2026-10-09), the last version before this changelog existed.

### Added

- Skills: `emode` (as `enzo-mode`), `pr`, `prior-art-check` (with a stuck mode), `retro`, `wayfinder`, `asd-ste100`, `new-bot`, `teach`, `improve`, `grill-with-docs`, `apresentacao-animada`, `avaliar-como-professor`, `performance`, `senior-check`, `principles`, `pr-head-review`, `be-delusional`, `estilo-apps`, `4d`.
- Checks: `scripts/skill-lint.py`, `scripts/no-new-comments.py` (run by `scripts/verify`), the `pretool-checks` hook wired into the settings template, skill cost in the token report, and `scripts/doctor` checking the installed harness.

### Changed

- `emode` routes to specialist bots (one hop, allowlist), asks for plan approval in a question box, and offers `be-delusional`.
- Loose root files moved into folders; text rules that a script can enforce became checks.

### Removed

- The token-engine integration.
- The Cursor and Codex plugin manifests; the kit ships only the Claude Code plugin.

[Unreleased]: https://github.com/Bossmann007/estack/compare/v0.3.1...HEAD
[0.3.1]: https://github.com/Bossmann007/estack/releases/tag/v0.3.1
