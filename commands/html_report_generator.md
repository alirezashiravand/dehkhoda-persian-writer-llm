---
description: Persian interpretive report as HTML, with summary, argument and conclusion
argument-hint: [question the report answers, and the data]
---

Work with the persian-writer-dehkhoda skill. Skill root: `${CLAUDE_PLUGIN_ROOT}`

1. Read `${CLAUDE_PLUGIN_ROOT}/SKILL.md` (base rules and domain routing).
2. Read `${CLAUDE_PLUGIN_ROOT}/core/reasoning.md`: the output must contain a conclusion, an argument and a summary.
3. Follow `${CLAUDE_PLUGIN_ROOT}/modes/html-report.md` step by step.

User request: $ARGUMENTS

If the request is empty or the data is not enough to reach a conclusion, ask before writing. Never invent numbers, names or dates. Write the output in Persian.
