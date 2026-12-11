---
tags: [unhobble-harness]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Quick audit of our KYC agent (folder kyc_agent/, it runs on claude-sonnet-5-5): are we holding it back with too many instructions? Report only, don't touch anything.

Input files: kyc_agent/
