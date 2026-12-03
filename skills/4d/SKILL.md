---
name: 4d
description: >
  Guided 4D questions (Delegation, Description, Discernment, Diligence) that train
  the user, one card at a time, to plan how they work with AI. Use at a
  project start (before a spec) or after a grilling/brainstorm round, or on
  "/4d", "4D", "AI fluency". Not for every task: skip small edits and routine work.
---

# 4d

Eight questions, two per D, asked one at a time so the user learns them by use. Ends with a 4D card to paste at the
top of a brief or `SPEC.md`.

Source: Anthropic's AI Fluency framework (the 4Ds). The questions are written for this kit; no text is copied from
other skills.

## Steps

1. Read the context first: the repo's `AGENTS.md`, `SPEC.md` or brief, and what the user just said. The options on
   every card come from it, so a card never offers a generic answer. Check: you can name the project in one line;
   if not, ask that one line in plain text before the first card.
2. Ask exactly 8 questions in the order D1 to D8 (table below). One question per `AskUserQuestion` call: the questions array of length 1. Never show the list of questions, and never ask the next one before
   the user answered. Check: each call carried one question, and the next call went out only after the previous answer arrived.
   - Before the card, write at most one short example line.
   - Header: the "Header" column, at most 12 characters. In another chat language, translate it and shorten to 12.
   - Question: in the user's chat language (Brazilian Portuguese when the user writes it), built from the table intent.
   - Options: 4, labeled `A)`, `B)`, `C)`, `D)`, written from the project context, the recommended one first and
     ending with "(Recommended)". The automatic "Other" option is where the user answers by voice or free text; say
     so in the first card. An "Other" answer is a real answer: condense it into the card line, never record it as open.
   - If an answer is weak or vague, give ONE line: what was missing and why it matters. Then move on; do not block
     or lecture.
3. Close with the 4D card and the training line (format below), in the chat, ready to paste at the top of a brief or
   `SPEC.md`. Do not write any file by default.
   Check: the card has 8 lines, one per question, each in the user's own words condensed, and one training line.

If `AskUserQuestion` is not available (no user present, a routine), ask the same 8 questions one at a time in plain
text and wait for each answer; never send them as one list.

## Questions

### Delegation

| ID | Header | Intent |
|---|---|---|
| D1 | `D1 Delegação` | Problem: what problem does this project solve, and what does success look like? |
| D2 | `D2 Quem faz` | Platform and task: which parts go to AI (which bot, tool or model) and which stay with the user? |

### Description

| ID | Header | Intent |
|---|---|---|
| D3 | `D3 Produto` | Product: what is the final output (format, audience, size, style)? |
| D4 | `D4 Postura` | Process and performance: how should the AI approach it, and how should it behave: a critical reviewer that challenges, or a supportive helper? |

### Discernment

| ID | Header | Intent |
|---|---|---|
| D5 | `D5 Qualidade` | Product: how will you know the result is good? Point to the `verification-planning` skill for the actual check; do not design it here. |
| D6 | `D6 Alerta` | Process and performance: what would make you distrust the output or the AI's reasoning, and what will you watch for? |

### Diligence

| ID | Header | Intent |
|---|---|---|
| D7 | `D7 Dados` | Creation: does it involve sensitive data or other people's data, and is the chosen tool appropriate for that? |
| D8 | `D8 Entrega` | Deployment and transparency: who reviews, who ships or sends the result, and does anyone need to know AI helped? |

## Card format

```
4D card
D1 Delegation: <answer>
D2 Delegation: <answer>
D3 Description: <answer>
D4 Description: <answer>
D5 Discernment: <answer>
D6 Discernment: <answer>
D7 Diligence: <answer>
D8 Diligence: <answer>
Train next: <the weakest D and why, one line>
```

The weakest D is the one whose answers were vaguest or missing; name it so the user practices it next time.

## Failures

- The user skips a card or answers "I don't know" → give the one-line note, record "open" in that card line, and
  continue with the next D.
- `AskUserQuestion` returns an error or is not available → ask the same question in plain text, one at a time.
- A card's header is over 12 characters → shorten it before the call (the call can reject it).
- The context is too thin for 4 real options → ask the one-line project question from step 1, then build the options.
