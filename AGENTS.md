# AGENTS.md

Instructions for AI coding agents maintaining this repository, a collection of Agent Skills.

## Hard rules

- Do not create, modify or delete anything under `skills/` unless the user explicitly asks. Never add example or placeholder skills.
- Never invent functionality, fields, commands or install instructions. Verify against https://agentskills.io/specification and the agent's official docs.
- Do not run `scripts/create-skill.py` against `skills/` unless asked. Test with a temporary directory (`--dir`).

## Skill standards

- Follow the Agent Skills specification. Required: `name` (matches folder; lowercase, digits, single hyphens; max 64) and `description` (max 1024; what and when).
- Flat layout: `skills/<name>/SKILL.md`, optional `scripts/`, `references/`, `assets/`. Skills are self-contained and never depend on each other.
- Keep instructions concise. Every line costs context for every activation: no filler, no restating what the model already knows.
- Progressive disclosure: metadata is always loaded, the `SKILL.md` body on activation, other files only when needed. Keep `SKILL.md` under 500 lines; put detail in `references/`, linked one level deep by relative path.
- Add scripts and dependencies only when prose cannot do the job. Prefer the standard library.

## Maintenance

- Preserve backward compatibility: do not rename skills or change their behaviour incompatibly without being asked; bump `metadata.version` (semver) when a skill changes.
- When a skill is added, changed or removed, update the README catalogue and `CHANGELOG.md` in the same change.
- Keep the repository minimal: no frameworks, package managers, databases, servers or sites.

## Before finishing

```bash
python3 scripts/validate.py
python3 scripts/test_scripts.py
```

Both must pass. Report any failure plainly.
