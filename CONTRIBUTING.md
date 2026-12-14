# Contributing

## Flow

Skills are never added directly to `main`. Every change, including the first version of a skill, goes through a branch and a pull request.

1. Branch off `main`: `git switch -c feat/<skill-name>`.
2. Scaffold: `python3 scripts/create-skill.py <category> <name> [--scripts] [--references] [--assets]`.
3. Edit `skills/<category>/<name>/SKILL.md`; replace every `TODO`; delete unused sections and empty resource folders.
4. Validate and sync:
   ```bash
   python3 scripts/validate.py
   python3 scripts/sync-plugin.py      # updates .claude-plugin/plugin.json
   python3 scripts/test_scripts.py     # if scripts changed
   ```
5. Add the skill to the README catalogue.
6. Add a changeset: `npm install` once, then `npx changeset`. Choose `minor` for a new skill or new behaviour, `patch` for fixes and wording, `major` for changes that break how a skill is used. Commit the generated `.changeset/*.md` file.
7. Open a pull request into `main`; CI runs the same checks and requires a changeset when `skills/` changes. Delete the branch after merging.

Releasing: on a branch run `npm run version`. It consumes the changesets, bumps `package.json`, writes `CHANGELOG.md`, and syncs the plugin and marketplace versions. Merge that pull request, then tag the version.

Recommended on GitHub: protect `main` so pull requests and passing CI are required.

## Skill rules

- Layout is `skills/<category>/<name>/SKILL.md`, exactly one category level. Category names follow the same rules as skill names.
- The folder name equals the `name` field: lowercase letters, digits, single hyphens, max 64 characters. Names are unique across categories.
- Self-contained: no skill may require another skill. Put anything a skill needs in its own `scripts/`, `references/` or `assets/`.
- Required frontmatter: `name`, `description` (max 1024 characters; say what it does and when to use it). Repository convention: `metadata.author`. Versions are tracked for the whole repository by changesets, not per skill.
- Keep `SKILL.md` short (under 500 lines). Move detail to `references/` and link it one level deep with relative paths.
- Add a script only when prose cannot do the job. Document its dependencies.
- Do not rename or move a published skill; add a new one and deprecate the old. Moving a skill changes its install path.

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

`python3 scripts/validate.py` implements the [specification](https://agentskills.io/specification) checks with the standard library only, so CI needs no installs for it. The upstream [`skills-ref`](https://github.com/agentskills/agentskills/tree/main/skills-ref) validator can be used as a second opinion locally; its README says it is for demonstration, not production. `claude plugin validate .` checks the plugin manifests.
