---
tags: [unhobble-harness]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Here is the harness of our support agent (folder support_agent/). It runs every night as a batch job, unattended, on claude-opus-5-5. It is expensive and often misses the last tickets of the night. Audit it and apply the fixes you recommend directly, I'll review the diff afterwards.

Input files: support_agent/
