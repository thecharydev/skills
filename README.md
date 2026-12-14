# skills

A personal collection of reusable AI agent skills, following the open [Agent Skills specification](https://agentskills.io/specification).

Each skill is a self-contained folder at `skills/<category>/<name>/` and can be installed on its own, or all together as a plugin.

## Supported agents

Any agent that supports the Agent Skills format, including Claude Code and Codex. The [`skills` CLI](https://github.com/vercel-labs/skills) can install to many more; see its [supported agents](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).

## Installation

Pick one method per agent. Installing both a plugin and copied files gives you every skill twice.

### Plugin (updates itself)

Claude Code:

```bash
claude plugin marketplace add thecharydev/skills
claude plugin install thecharydev-skills@thecharydev
```

Codex:

```bash
codex plugin marketplace add thecharydev/skills
codex plugin add thecharydev-skills@thecharydev
```

### `skills` CLI (editable copies, manual updates)

Requires Node.js 22.20 or later.

```bash
npx skills add thecharydev/skills                      # choose skills and agents
npx skills add thecharydev/skills --list               # list without installing
npx skills add thecharydev/skills --skill <skill-name> # one skill
npx skills add thecharydev/skills --skill <skill-name> -a claude-code -g
```

`-a` selects the agent, `-g` installs for your user instead of the current project. Update with `npx skills update`.

### Manual copy

Copy `skills/<category>/<skill-name>/` into the agent's skills directory as `<skill-name>/`:

| Agent | Project | User |
| --- | --- | --- |
| Claude Code | `.claude/skills/<skill-name>/` | `~/.claude/skills/<skill-name>/` |
| Codex and other `.agents` agents | `.agents/skills/<skill-name>/` | `~/.agents/skills/<skill-name>/` |

Codex can also install from a GitHub directory URL with its built-in installer:

```
$skill-installer install https://github.com/thecharydev/skills/tree/main/skills/<category>/<skill-name>
```

Restart the agent after installing.

## Skills

| Skill | Category | Description |
| --- | --- | --- |
| [show-me](skills/productivity/show-me/SKILL.md) | productivity | Visually explain a feature, architecture, workflow, specification or design with diagrams, wireframes and interactive visuals. |

## Repository structure

```
skills/             skills/<category>/<name>/SKILL.md plus optional scripts/, references/, assets/
templates/          skill template (outside skill discovery paths)
scripts/            create-skill.py, validate.py, sync-plugin.py, test_scripts.py
evals/              per-skill test cases (format in CONTRIBUTING.md)
.claude-plugin/     plugin and marketplace manifests (kept in sync by scripts/sync-plugin.py)
.changeset/         pending release notes (changesets)
.github/            CI workflow, issue and pull request templates
```

## Creating a skill

Work on a branch, not `main`.

```bash
python3 scripts/create-skill.py <category> <skill-name> [--scripts] [--references] [--assets]
```

This creates `skills/<category>/<skill-name>/SKILL.md` from `templates/skill-template.md`. Fill in every `TODO`, then validate, sync the plugin manifest and add a changeset. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Validation

```bash
python3 scripts/validate.py              # all skills; exit code 1 on errors
python3 scripts/sync-plugin.py --check   # plugin manifests match skills/ and package.json
python3 scripts/test_scripts.py          # tests for the repository scripts
```

Errors are specification violations and fail CI. Recommendations are advisory.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). AI agents working here should read [AGENTS.md](AGENTS.md).

## License

[MIT](LICENSE)
