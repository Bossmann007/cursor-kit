# Trigger parity, PR 3b: skills 20-38 on v0.3.1 (19 of 19 skills committed)

Run date 2026-12-05. Plugin `cursor-kit` 0.3.1 at base commit 86c9f89 (master, with the PR 3a cases and the check-public gate). The 19 skills of this PR are unchanged since tag `v0.3.1` (`git diff v0.3.1 HEAD -- skills/` touches only `apresentacao-animada`, a PR 3a skill). Claude Code 2.1.337, model `claude-sonnet-5-5` (`--model sonnet`). Snapshot: stale once a skill description changes. The raw JSON report is not committed (it carries absolute paths and transcripts); rerun the commands to regenerate it.

```
claude plugin eval . --tag parity-3b --ablation none --runs 3 --threshold 0.66 -j 4 --model sonnet --trust-plugin --no-publish --max-cost-usd 10
claude plugin eval . --tag parity-3b --case <case name> --ablation none --runs 3 --threshold 0.66 -j 3 --model sonnet --trust-plugin --no-publish --max-cost-usd 2
claude plugin eval . --tag parity-3b --case setup-matt-pocock-skills-positive --ablation none --runs 3 --threshold 0.66 -j 3 --model sonnet --trust-plugin --no-publish --max-cost-usd 3
```

`--case` takes a plain glob (`*` and `?` only; brackets and braces match nothing), so one filter cannot select the whole set. The new cases carry the tags `parity` and `parity-3b`; `--tag parity` still runs all of PR 3a and 3b, and it can exit 1: `setup-matt-pocock-skills-positive` passes with no margin (2 of 3 is 0.67 against 0.66).

Result: all 19 skills in the range are committed (38 cases; the last pair came in a follow-up, see Follow-up). All 38 committed cases were at or above 0.66 (3 runs each) after the fixes below; the lowest was `setup-matt-pocock-skills-positive` at 2 of 3 (0.67). Since then the kit `simplify` was cut for the built-in and `simplify-positive` is below 0.66 (1 of 3, failing; see the `simplify` note), so 37 of 38 are at or above. Full run: 38 cases, 114 runs, 5 min 0 s, $7.67, exit 1 (two cases below 0.66). The two failures were reworded once and rerun alone (`--case`, 3 runs each, 11 s and 7 s, $0.37 together): `simplify-positive` now 3 of 3 (later 2 of 3 and then 1 of 3 on the built-in, see the `simplify` note); `setup-matt-pocock-skills-positive` still 0 of 3. After review, three cases were strengthened and rerun alone (3 runs each, $0.62 together), all 3 of 3: `wayfinder-positive` now needs both `Skill` calls (`grilling` and `domain-modeling`), `teach-positive` needs `MISSION.md` instead of `mission`, and `research-negative` uses a quick documentation lookup instead of a one-word factual question. The grader of `setup-matt-pocock-skills-positive` was then changed to accept the Portuguese form of its marker (below) and that case alone was rerun (`--case setup-matt-pocock-skills-positive --runs 3 --max-cost-usd 3`, 8 s, $0.18, exit 0): 2 of 3. The other committed cases come from the full run. Every run in PR 3b, including probes, diagnostics and this rerun, cost $11.42 in total; no single command passed its `--max-cost-usd` cap.

## Case design

- Same shape as PR 3a (see `parity-3a.md`): the positive passes when `Skill` is called with `cursor-kit:<name>`; the near-miss passes when `Skill` is never called with `<name>` under any namespace and the reply is non-empty (`replied`).
- User-only skills (`disable-model-invocation: true`): `retro`, `setup-matt-pocock-skills`, `teach`, `wayfinder` (`handoff` is in 3a). The positive is the slash command, which is not a `Skill` call in the trace, so it is graded on a marker the skill requires and the prompt does not contain; the near-miss is the natural-language request and is structural (the model cannot call a user-only skill), not a test of description wording.
  - `retro`: the skill's step 1 is a `Skill` call for `writing-for-agents`. Graded on that call (the skill does not exist in the plugin, so the call errors; the trace still records it). Fragile if that step is edited or the skill is added.
  - `wayfinder`: the skill's step 1 is two `Skill` calls, `grilling` and `domain-modeling`. Graded on both calls (two graders). Fragile if the skill stops requiring them; both calls must happen, because `grilling` alone can fire on a planning prompt.
  - `teach`: graded on the reply containing `MISSION.md`, a file name the skill defines. A natural-language probe (`Teach me SQL joins.`, not committed) scored 0 of 3 on the looser word `mission`, which the grader first used. English only: a reply in another language misses it.
  - `setup-matt-pocock-skills`: graded on the reply containing `triage label` or `labels? de triagem` (case-insensitive). The first version had the English form only. With the plain `/setup-matt-pocock-skills` prompt the marker scored 3 of 3 in an uncommitted probe and 1 of 3 in the full run; the cause of the plain-prompt failures was not verified (those runs used 9 to 10 turns against `max_turns: 4` and no trace was kept). The committed prompt (`/setup-matt-pocock-skills` plus an instruction in Portuguese not to explore) was the one allowed rewording, an instruction and not a trigger taken from the skill description; it scores 0 of 3, and the trace shows why: the skill loaded and answered correctly in Portuguese ("labels de triagem"), so the English marker missed. That was a grader false negative, not a trigger failure. The owner decided on 2026-12-05 to fix the grader and keep the prompt: the regex gained the Portuguese form and nothing else. It then scores 2 of 3, so it passes with no margin; the failing run did not contain either form (cause not verified, no trace was kept).
- `simplify`: the kit skill was deleted (SPEC D13, Enzo 2026-12-05); the positive now expects a `Skill` call to the built-in bare `simplify`, same prompt, grader `"skill"\s*:\s*"simplify"`. Rerun alone (`--case 'simplify-*' --runs 3 --max-cost-usd 1`, $0.34): positive 2 of 3 (0.67), negative 3 of 3. A second rerun on the final head of the same PR (3 runs, $0.34): positive 1 of 3 (0.33), negative 3 of 3. So 3 of 6 runs fired the built-in and the case is below the 0.66 threshold: it is marked failing here and the grader was not weakened. Every failed run called no `Skill` at all. The built-in is in the eval sandbox. Before the deletion the positive pinned `cursor-kit:simplify` and scored 3 of 3. The first wording ("essa função ...") scored 0 of 3: the model never called `Skill` and went looking for a function that did not exist. The reworded prompt names no object (`A feature acabou de funcionar e os testes passam ...`) and scores 3 of 3.
- Four of the near-misses (`retro`, `setup-matt-pocock-skills`, `teach`, `wayfinder`) are structural and cannot fail, so "38 of 38" overstates what the trigger evidence shows; the other 15 near-misses can.
- Near-miss strength varies. Some sit on the description's own exclusion (tiny edits for `prior-art-check` and `verification-planning`, an unknown-author PR for `pr-head-review`); others only share the topic (a definition request for `performance`, `prototype`, `tdd`, `setup-ai-memory`, `resolving-merge-conflicts`); `research` uses a quick documentation lookup (it first used a one-word factual question, which was too far from the topic).
- The `simplify` and `performance` positives reuse the description's own keywords nearly verbatim (that is how PR 3a built them), so they test keyword matching more than natural phrasing.
- Prompts avoid every term counted by `scripts/check-public.sh`.
- Probabilistic (SPEC section 14): 3 runs bound the noise, they do not remove it. A pass does not show the skill is the only one that fires.

## Follow-up

The last `setup-*` skill of the range was held out of the first PR: its name holds a term that `scripts/check-public.sh` counts, and its case lines would have pushed the count over the budget of 284. The follow-up committed the pair without raising the budget: it rewrote enough other lines (the term was not needed there) to lower the count to 282 (budget `personal_term_lines` 282). The pair was not rerun; the case files are the ones held in the PR 3b body, and its two rows are from the full run above (38 cases, 114 runs, $7.67), 3 of 3 each. No skill text changed in the follow-up.

## Scores (passes of 3 runs)

| Case | Passes | Score |
|---|---:|---:|
| performance-negative | 3/3 | 1.00 |
| performance-positive | 3/3 | 1.00 |
| pr-head-review-negative | 3/3 | 1.00 |
| pr-head-review-positive | 3/3 | 1.00 |
| pr-negative | 3/3 | 1.00 |
| pr-positive | 3/3 | 1.00 |
| principles-negative | 3/3 | 1.00 |
| principles-positive | 3/3 | 1.00 |
| prior-art-check-negative | 3/3 | 1.00 |
| prior-art-check-positive | 3/3 | 1.00 |
| prototype-negative | 3/3 | 1.00 |
| prototype-positive | 3/3 | 1.00 |
| research-negative | 3/3 | 1.00 |
| research-positive | 3/3 | 1.00 |
| resolving-merge-conflicts-negative | 3/3 | 1.00 |
| resolving-merge-conflicts-positive | 3/3 | 1.00 |
| retro-negative | 3/3 | 1.00 |
| retro-positive | 3/3 | 1.00 |
| senior-check-negative | 3/3 | 1.00 |
| senior-check-positive | 3/3 | 1.00 |
| setup-ai-memory-negative | 3/3 | 1.00 |
| setup-ai-memory-positive | 3/3 | 1.00 |
| setup-matt-pocock-skills-negative | 3/3 | 1.00 |
| setup-matt-pocock-skills-positive | 2/3 | 0.67 |
| setup-project-negative | 3/3 | 1.00 |
| setup-project-positive | 3/3 | 1.00 |
| setup-pucpr-negative | 3/3 | 1.00 |
| setup-pucpr-positive | 3/3 | 1.00 |
| simplify-negative | 3/3 | 1.00 |
| simplify-positive | 1/3 | 0.33 (FAILING, below 0.66; the built-in routes unreliably) |
| tdd-negative | 3/3 | 1.00 |
| tdd-positive | 3/3 | 1.00 |
| teach-negative | 3/3 | 1.00 |
| teach-positive | 3/3 | 1.00 |
| verification-planning-negative | 3/3 | 1.00 |
| verification-planning-positive | 3/3 | 1.00 |
| wayfinder-negative | 3/3 | 1.00 |
| wayfinder-positive | 3/3 | 1.00 |
