---
name: find-skills
description: Helps users discover and install agent skills when they ask questions like "how do I do X", "find a skill for X", "is there a skill that can...", or express interest in extending capabilities. This skill should be used when the user is looking for functionality that might exist as an installable skill.
---

# Find Skills

This skill helps you discover and install skills from the open agent skills ecosystem.

## When to Use This Skill

Use this skill when the user:

- Asks "how do I do X" where X might be a common task with an existing skill
- Says "find a skill for X" or "is there a skill for X"
- Asks "can you do X" where X is a specialized capability
- Expresses interest in extending agent capabilities
- Wants to search for tools, templates, or workflows
- Mentions they wish they had help with a specific domain (design, testing, deployment, etc.)

## What is the Skills CLI?

The Skills CLI (`npx skills`) is the package manager for the open agent skills ecosystem. Skills are modular packages that extend agent capabilities with specialized knowledge, workflows, and tools.

**Key commands:**

- `npx skills find [query] [--owner <owner>]` - Search for skills interactively or by keyword, optionally scoped to a GitHub owner
- `npx skills add <package>` - Install a skill from GitHub or other sources
- `npx skills update` - Update all installed skills

**Browse skills at:** https://skills.sh/

## Step 0: Check what is already installed (cheap)

Read `~/.claude/skill-index.md` (one compact file, ~1k tokens: every enabled skill, one line each). Do NOT open individual SKILL.md files or list plugin directories to browse. If the file is missing or older than 7 days, run `python3 ~/Projects/estack/scripts/build-skill-index.py` first. If an installed skill fits, name it and stop; only continue to the public search below when nothing installed matches.

## How to Help Users Find Skills

### Step 1: Understand What They Need

When a user asks for help with something, identify:

1. The domain (e.g., React, testing, design, deployment) Check: the domain is named in one word or phrase, e.g. `react testing`.
2. The specific task (e.g., writing tests, creating animations, reviewing PRs) Check: the task is one concrete action, e.g. `writing tests`.
3. Whether this is a common enough task that a skill likely exists Check: the answer is yes or no, with the reason in one line, e.g. `common task`.

### Step 2: Check the Leaderboard First

Before running a CLI search, check the [skills.sh leaderboard](https://skills.sh/) to see if a well-known skill already exists for the domain. The leaderboard ranks skills by total installs, surfacing the most popular and battle-tested options.

For example, top skills for web development include:
- `vercel-labs/agent-skills` — React, Next.js, web design (100K+ installs each)
- `anthropics/skills` — Frontend design, document processing (100K+ installs)

### Step 3: Search for Skills

If the leaderboard doesn't cover the user's need, run the find command:

```bash
npx skills find [query] [--owner <owner>]
```

For example:

- User asks "how do I make my React app faster?" → `npx skills find react performance`
- User asks "can you help me with PR reviews?" → `npx skills find pr review`
- User asks "I need to create a changelog" → `npx skills find changelog`

### Step 4: Verify Quality Before Recommending

**Do not recommend a skill based solely on search results.** Always verify:

1. **Install count** — Prefer skills with 1K+ installs. Be cautious with anything under 100. Check: the count is shown in `npx skills find <query>` output or on skills.sh.
2. **Source reputation** — Official sources (`vercel-labs`, `anthropics`, `microsoft`) are more trustworthy than unknown authors. Check: the owner in the `npx skills find` output matches the source you name.
3. **GitHub stars** — Check the source repository. A skill from a repo with <100 stars should be treated with skepticism. Check: `gh repo view <owner/repo> --json stargazerCount -q .stargazerCount` prints the stars before you recommend it.

### Step 5: Present Options to the User

When you find relevant skills, present them to the user with:

1. The skill name and what it does Check: the name matches the `npx skills find <query>` output.
2. The install count and source Check: the count is the one `npx skills find` shows on skills.sh, not a guess.
3. The install command they can run Check: the command is `npx skills add <owner/repo@skill>` exactly as printed.
4. A link to learn more at skills.sh Check: the link opens at `https://skills.sh/`.

Example response:

```
I found a skill that might help! The "react-best-practices" skill provides
React and Next.js performance optimization guidelines from Vercel Engineering.
(185K installs)

To install it:
npx skills add vercel-labs/agent-skills@react-best-practices

Learn more: https://skills.sh/vercel-labs/agent-skills/react-best-practices
```

### Step 6: Offer to Install

If the user wants to proceed, you can install the skill for them:

```bash
npx skills add <owner/repo@skill> -g -y
```

The `-g` flag installs globally (user-level) and `-y` skips confirmation prompts.

## Common Skill Categories

When searching, consider these common categories:

| Category        | Example Queries                          |
| --------------- | ---------------------------------------- |
| Web Development | react, nextjs, typescript, css, tailwind |
| Testing         | testing, jest, playwright, e2e           |
| DevOps          | deploy, docker, kubernetes, ci-cd        |
| Documentation   | docs, readme, changelog, api-docs        |
| Code Quality    | review, lint, refactor, best-practices   |
| Design          | ui, ux, design-system, accessibility     |
| Productivity    | workflow, automation, git                |

## Tips for Effective Searches

1. **Use specific keywords**: "react testing" is better than just "testing" Check: `npx skills find <keywords>` returns hits with those words.
2. **Try alternative terms**: If "deploy" doesn't work, try "deployment" or "ci-cd" Check: `npx skills find <alternative>` returns hits when the first query does not.
3. **Check popular sources**: Many skills come from `vercel-labs/agent-skills` or `ComposioHQ/awesome-claude-skills` Check: `npx skills find <keywords> --owner <owner>` confirms the owner ships the skill.

## When No Skills Are Found

If no relevant skills exist:

1. Acknowledge that no existing skill was found Check: `npx skills find <query>` was run and returned no match before you say so.
2. Offer to help with the task directly using your general capabilities Check: the offer names the task you can do directly, after `npx skills find <query>` found nothing.
3. Suggest the user could create their own skill with `npx skills init` Check: `npx skills init <name>` is offered only, not run unasked.

Example:

```
I searched for skills related to "xyz" but didn't find any matches.
I can still help you with this task directly! Would you like me to proceed?

If this is something you do often, you could create your own skill:
npx skills init my-xyz-skill
```

## Failures

- `npx skills find` prints nothing → run one broader keyword (`npx skills find <one word>`), then follow When No Skills Are Found.
- Skill index missing or older than 7 days → run `python3 ~/Projects/estack/scripts/build-skill-index.py` (Step 0), then search again.
- `npx skills` not found → say so and name the command you could not run; do not claim a skill was found.
