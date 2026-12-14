---
name: {{name}}
description: TODO what the skill does, and when to use it (include keywords that should trigger it). Max 1024 characters.
metadata:
  author: thecharydev
---
<!--
Template for new skills. Not discovered by agents (it is not named SKILL.md and lives outside skills/).
scripts/create-skill.py copies this to skills/<name>/SKILL.md, fills {{name}} and strips these comments.

REQUIRED by the Agent Skills spec (https://agentskills.io/specification):
  frontmatter `name` (1-64 chars, lowercase letters/digits/hyphens, no leading/trailing/double hyphen, equals directory name)
  frontmatter `description` (1-1024 chars, what it does and when to use it)
  a non-empty Markdown body

OPTIONAL spec fields: license, compatibility (max 500 chars), metadata (string->string map), allowed-tools (experimental).

REPOSITORY CONVENTIONS (not in the spec): metadata.author and the section layout below. Versioning is repo-level (changesets), not per skill.
Delete sections that do not apply. Keep the body short (spec guidance: under 500 lines, ~5000 tokens);
move long material to references/ and link it one level deep.
-->

# TODO Skill title

## Objective

TODO One or two sentences: the outcome this skill produces.

## Activation criteria

Use when:
- TODO situation or user phrasing that should trigger this skill

Do not use when:
- TODO nearby situation that should not trigger it

## Constraints

- TODO rules the agent must follow (scope limits, things never to do)

## Workflow

1. TODO first step
2. TODO next step
3. TODO final step

## Output expectations

TODO What the result looks like: format, location, level of detail.

## Verification

- TODO how the agent confirms the result is correct before finishing

## References

<!-- Link only files that exist in this skill, e.g. [details](references/REFERENCE.md) or scripts/run.sh -->
- TODO
