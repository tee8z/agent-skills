---
name: ste-system-docs
description: Use for Markdown system documentation and technical PR descriptions, including architecture, operations, runbooks, and troubleshooting. Apply STE-informed prose and faithful visuals. Excludes ordinary prose and code-only work.
metadata:
  short-description: Clear system docs with STE and faithful visuals
---

# STE System Documentation

Inspect relevant code, configuration, logs, tests, and docs. Separate verified
behavior from hypotheses and unknowns. Preserve commands, identifiers, paths,
API names, and project terms exactly; use one term per concept.

## Write STE-Informed Prose

- Prefer active voice; use passive only when the agent is unknown and active
  voice changes the meaning.
- Limit descriptive sentences to 25 words and procedures to 20 words per sentence.
- Keep one topic or instruction per sentence, except simultaneous actions.
- Put conditions first; start instructions with imperative verbs.
- Keep single-topic paragraphs to six sentences. Use concrete words and lists
  for many items; avoid vague pronouns, idioms, and decorative synonyms.
- Define abbreviations once. Preserve accurate project-specific nouns and verbs.
- Reserve `WARNING` and `CAUTION` for real risks; state the action and possible result.

Call the result STE-informed unless the complete ASD-STE100 standard and
controlled dictionary were checked. Use the [official site](https://www.asd-ste100.org/)
as the primary reference.

## Choose Faithful Visuals

Prefer a small diagram or table over lengthy explanations, including in PR
descriptions. Use prose when a visual adds no clarity.

Use Mermaid flowcharts for dependencies, data flow, or decisions.
Use sequence diagrams for ordered messages; state/data diagrams only when semantics fit.
Use ASCII for irregular topology, nesting, file trees, or terminal output;
tables for mappings or comparisons.

Never invent or alter relationships to fit a diagram. Keep names consistent and
label important edges and conditions. Keep Mermaid compatible with GitHub and
VS Code.
Fence ASCII as `text`; use spaces, portable characters, and monospaced alignment.
Do not repeat the visual in prose.

## Deliver Usable Markdown

Lead with the operational outcome; PR descriptions state behavior and validation.
For a PR description, follow [pull-requests.md](references/pull-requests.md):
its section order, evidence rules, and examples.
Label fences, distinguish commands from output, give expected diagnostic results,
and link authoritative sources.
Troubleshooting branches must use observable signals and end with an action,
verified healthy state, or escalation point.

Verify claims, terminology, sentence limits, voice, instruction order, and command
safety/scope. Check visual accuracy; validate Mermaid when possible and inspect
ASCII alignment.
