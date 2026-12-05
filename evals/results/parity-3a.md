# Trigger parity, PR 3a: skills 1-19 on v0.3.1

Run date 2026-12-05. Plugin `cursor-kit` 0.3.1 at base commit 438eabc. Claude Code 2.1.337, model `claude-sonnet-5-5` (`--model sonnet`). Snapshot: stale once a skill description changes. The raw JSON report is not committed (it carries absolute paths and transcripts); rerun the commands to regenerate it.

```
claude plugin eval . --tag parity --ablation none --runs 3 --threshold 0.66 -j 4 --model sonnet --trust-plugin --no-publish --max-cost-usd 15
claude plugin eval . --tag control --ablation none --runs 3 --threshold 0.66 --model sonnet --trust-plugin --no-publish
```

Result: 38 of 38 parity cases at or above 0.66 (3 runs each); the control scores 0 of 3. Full run (39 cases, 117 runs, 5 min 11 s, $7.82) before review; after review the three positives whose prompts held personal terms (`avaliar-como-professor`, `estilo-apps`, `new-bot`) and the control (retagged `control` only) were rerun alone ($0.92). The 35 other parity cases are from the full run; a full rerun after the retag was not done.

`negative-control` fails by design: it uses the 4d prompt (the same prompt scores 3/3 in `4d-positive`) and expects a route `cursor-kit:no-such-route`. It scores 0 of 3, so the `tool_used` name match discriminates, and `--tag control` exits 1. It is tagged `control` only, so `--tag parity` exit 0 means all parity cases passed.

## Case design

- Positive: a prompt built from the trigger phrases of the skill's description; passes when `Skill` is called with `cursor-kit:<name>`. The prefix is pinned because the sandbox also has a bare built-in `code-review`; the plugin rename (PR 16) rewrites it.
- Near-miss: a prompt that matches the description's exclusions or sits next to its topic; passes when `Skill` is never called with `<name>` under any namespace and the run produced a non-empty reply (`replied`), so a run that never answers cannot pass.
- `handoff` is user-only (`disable-model-invocation: true`). Positive: the slash command `/handoff`, which is not a `Skill` call in the trace, so it passes when the reply contains `suggested skills` (a section the skill requires). This marker is fragile: a separate probe (not committed) gave 2 of 3 for `/handoff` and 0 of 3 for the natural-language prompt (3 of 3 in the committed runs). Near-miss: the natural-language request; this one is structural (the model cannot call a user-only skill), not a test of description wording.
- Probabilistic (SPEC section 14): 3 runs bound the noise, they do not remove it. A pass does not show the skill is the only one that fires.

## Scores (passes of 3 runs)

| Case | Passes | Score |
|---|---:|---:|
| 4d-negative | 3/3 | 1.00 |
| 4d-positive | 3/3 | 1.00 |
| ai-memory-curate-negative | 3/3 | 1.00 |
| ai-memory-curate-positive | 3/3 | 1.00 |
| apresentacao-animada-negative | 3/3 | 1.00 |
| apresentacao-animada-positive | 3/3 | 1.00 |
| asd-ste100-negative | 3/3 | 1.00 |
| asd-ste100-positive | 3/3 | 1.00 |
| avaliar-como-professor-negative | 3/3 | 1.00 |
| avaliar-como-professor-positive | 3/3 | 1.00 |
| be-delusional-negative | 3/3 | 1.00 |
| be-delusional-positive | 3/3 | 1.00 |
| blindspot-pass-negative | 3/3 | 1.00 |
| blindspot-pass-positive | 3/3 | 1.00 |
| code-review-negative | 3/3 | 1.00 |
| code-review-positive | 3/3 | 1.00 |
| diagnosing-bugs-negative | 3/3 | 1.00 |
| diagnosing-bugs-positive | 3/3 | 1.00 |
| digest-files-negative | 3/3 | 1.00 |
| digest-files-positive | 3/3 | 1.00 |
| domain-modeling-negative | 3/3 | 1.00 |
| domain-modeling-positive | 3/3 | 1.00 |
| emode-negative | 3/3 | 1.00 |
| emode-positive | 3/3 | 1.00 |
| estilo-apps-negative | 3/3 | 1.00 |
| estilo-apps-positive | 3/3 | 1.00 |
| find-skills-negative | 3/3 | 1.00 |
| find-skills-positive | 3/3 | 1.00 |
| grill-with-docs-negative | 3/3 | 1.00 |
| grill-with-docs-positive | 3/3 | 1.00 |
| grilling-negative | 3/3 | 1.00 |
| grilling-positive | 3/3 | 1.00 |
| handoff-negative | 3/3 | 1.00 |
| handoff-positive | 3/3 | 1.00 |
| improve-negative | 3/3 | 1.00 |
| improve-positive | 3/3 | 1.00 |
| negative-control | 0/3 | 0.00 |
| new-bot-negative | 3/3 | 1.00 |
| new-bot-positive | 3/3 | 1.00 |
