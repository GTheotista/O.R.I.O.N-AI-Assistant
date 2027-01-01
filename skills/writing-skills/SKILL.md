---
name: writing-skills
description: Use when creating, revising, testing, or packaging an agent skill; define triggers, workflow, constraints, examples, and validation before release.
---

# Skill Authoring and Evaluation

Owner agent: `software-engineer` (review structural checks with `quality-reviewer`).

A skill is reusable operational knowledge with a clear trigger and a checkable outcome. Avoid turning a one-off solution diary into a permanent procedure.

## Design

- State a narrow `name` and a concise `description` (`Use when ...`) that clearly signals when it applies without overlapping sibling skills.
- Keep always-loaded context small; push deep schemas, scripts, and templates into optional files inside the skill folder.
- Define prerequisites, inputs, procedure, decision points, safety limits, anti-patterns, `Output Artifact`, and failure handling.
- Distinguish mandatory gates from recommendations and exceptions. Do not silently waive ORION's Universal Understanding Checkpoint.

## Minimal `SKILL.md` Starter Template

```markdown
---
name: <kebab-case-name>
description: Use when <specific trigger and expected output>.
---

# <Title>

Owner agent: `<agent>`. Hand off <adjacent work> to `<other-agent>`.

## 1. Procedure
...
## Anti-Patterns
...
## Output Artifact
...
```

## Test & Structural Verification

- Create pressure scenarios covering normal, ambiguous, edge, adversarial (prompt injection / secret access), and non-applicable cases.
- Verify the agent invokes the skill when appropriate and avoids it when inappropriate.
- For ORION installations, run `python -B scripts/orion-selfcheck.py` from the ORION skill root (e.g., `~/.claude/skills/orion/` or `skills/orion/` in the source repo; must exit `0`) and confirm `SKILL.md`, `references/skill-routing-matrix.md`, `README.md`, and `EXPECTED_SKILLS` stay synchronized.
- Scan for secrets, personal paths (`C:\Users\...`, `/Users/...`), stray non-requested scripts (CJK, Hangul, Kana, Cyrillic, Arabic, replacement chars), and broken links.
- Never install packages or alter host `settings.json` to make a skill test pass; fail fast as `BLOCKED` on host denials.

## Release

Version changes, summarize behavior changes in `references/roadmap.md`, preserve provenance, regenerate and commit the pinned manifests from the source repo root (`python -B skills/orion/scripts/verify-release.py --write-hooks-manifest --write-distribution-manifest`), and update inventory. Never claim behavioral compliance is proven until real runtime scenarios pass.

## Anti-Patterns

- Creating a second micro-skill for a workflow step that belongs inside an existing skill.
- Writing vague descriptions like `"Helps with coding tasks"`.
- Adding skills unrelated to the user's actual roles.
