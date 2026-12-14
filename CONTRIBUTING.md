# Contributing

## Skill rules

- One flat folder per skill: `skills/<name>/SKILL.md`. No category subfolders.
- The folder name equals the `name` field: lowercase letters, digits, single hyphens, max 64 characters.
- Self-contained: no skill may require another skill. Put anything a skill needs in its own `scripts/`, `references/` or `assets/`.
- Required frontmatter: `name`, `description` (max 1024 characters; say what it does and when to use it). Repository convention: `metadata.author` and `metadata.version` (quoted string).
- Keep `SKILL.md` short (under 500 lines). Move detail to `references/` and link it one level deep with relative paths.
- Add a script only when prose cannot do the job. Document its dependencies.

## Workflow

1. `python3 scripts/create-skill.py <name> [--scripts] [--references] [--assets]`
2. Edit `skills/<name>/SKILL.md`; replace every `TODO`; delete unused sections and empty resource folders.
3. `python3 scripts/validate.py` and fix all errors.
4. Add the skill to the README catalogue and an entry to `CHANGELOG.md`.
5. Open a pull request. CI runs the same validation.

Version `metadata.version` with semver: patch for wording fixes, minor for new behaviour, major for changes that break how the skill is used. Do not rename a published skill; add a new one and deprecate the old.

## Evals

Test cases for a skill live in `evals/<skill-name>/cases.md`. There is no eval engine: run each case by hand (or with your agent's own tooling) in a fresh session with the skill installed, and record pass or fail. Use one line per case:

```
- [activation] "prompt that should trigger the skill" -> skill is used
- [no-activation] "similar prompt that should not" -> skill is not used
- [behaviour] "prompt" -> expected steps or decisions
- [edge] "unusual or ambiguous input" -> expected handling
- [quality] "prompt" -> output meets: <concrete, checkable criteria>
```

Cover at least one case in each category. Re-run the cases when the description or workflow changes; a changed `description` affects activation for every case.

## Validation

`python3 scripts/validate.py` implements the [specification](https://agentskills.io/specification) checks with the standard library only, so CI needs no installs. The upstream [`skills-ref`](https://github.com/agentskills/agentskills/tree/main/skills-ref) validator can be used as a second opinion locally; its README says it is for demonstration, not production, so it is not a CI dependency.
