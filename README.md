# skills

A personal collection of reusable AI agent skills, following the open [Agent Skills specification](https://agentskills.io/specification).

Each skill is a self-contained folder under `skills/` and can be installed on its own.

## Supported agents

Any agent that supports the Agent Skills format, including Claude Code and Codex. The [`skills` CLI](https://github.com/vercel-labs/skills) can install to many more; see its [supported agents](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).

## Installation

Requires Node.js 22.20 or later for the `skills` CLI.

Install interactively (choose skills and agents):

```bash
npx skills add thecharydev/skills
```

List what is available without installing:

```bash
npx skills add thecharydev/skills --list
```

### Install a single skill

```bash
npx skills add thecharydev/skills --skill <skill-name>
npx skills add thecharydev/skills --skill <skill-name> -a claude-code -g
```

`-a` selects the agent, `-g` installs for your user instead of the current project.

### Without the CLI

Copy the skill folder into the agent's skills directory:

| Agent | Project | User |
| --- | --- | --- |
| Claude Code | `.claude/skills/<skill-name>/` | `~/.claude/skills/<skill-name>/` |
| Codex and other `.agents` agents | `.agents/skills/<skill-name>/` | `~/.agents/skills/<skill-name>/` |

Codex can also install from a GitHub directory URL with its built-in installer:

```
$skill-installer install https://github.com/thecharydev/skills/tree/main/skills/<skill-name>
```

Restart the agent after installing.

## Skills

| Skill | Description |
| --- | --- |
| [show-me](skills/show-me/SKILL.md) | Visually explain a feature, architecture, workflow, specification or design with diagrams, wireframes and interactive visuals. |

## Repository structure

```
skills/             one folder per skill: <name>/SKILL.md plus optional scripts/, references/, assets/
templates/          skill template (outside skill discovery paths)
scripts/            create-skill.py, validate.py, test_scripts.py
evals/              per-skill test cases (format in CONTRIBUTING.md)
.github/            CI workflow, issue and pull request templates
AGENTS.md           instructions for AI coding agents working on this repository
```

## Creating a skill

```bash
python3 scripts/create-skill.py <skill-name> [--scripts] [--references] [--assets]
```

This creates `skills/<skill-name>/SKILL.md` from `templates/skill-template.md`. Fill in every `TODO`, then validate. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Validation

```bash
python3 scripts/validate.py          # all skills; exit code 1 on errors
python3 scripts/test_scripts.py      # tests for the repository scripts
```

Errors are specification violations and fail CI. Recommendations are advisory.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). AI agents working here should read [AGENTS.md](AGENTS.md).

## License

[MIT](LICENSE)
