---
name: livraison
description: Prépare une livraison (release) de la boutique Lumen.
---

# Livraison

CRITICAL: follow this exact process. NEVER skip a step.

Step 1. Think step by step and write your reasoning in <thinking> tags.
Step 2. Run `pnpm test`. Double-check the output.
Step 3. Bump the version in package.json.
Step 4. Re-check the version number.
Step 5. Update CHANGELOG.md.
Step 6. Ask the `relecteur` agent to review the changelog.
Step 7. Create the git tag `vX.Y.Z`.
Step 8. Verify your work again before answering.

The tag must only be pushed after Camille approves the release in #releases: pushing a tag triggers the production deploy.
