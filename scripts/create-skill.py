#!/usr/bin/env python3
"""Create skills/<category>/<name>/SKILL.md from templates/skill-template.md.

Usage: python3 scripts/create-skill.py CATEGORY NAME [--scripts] [--references] [--assets]
                                       [--description TEXT] [--dir SKILLS_DIR]
Never overwrites an existing skill. Standard library only.
"""
import argparse
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("validate", ROOT / "scripts" / "validate.py")
validate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validate)  # reuse the spec's name rules instead of copying them


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("category", help="category folder, e.g. productivity (same naming rules as a skill name)")
    p.add_argument("name", help="skill name: lowercase letters, digits, hyphens (max 64)")
    for r in ("scripts", "references", "assets"):
        p.add_argument(f"--{r}", action="store_true", help=f"also create {r}/")
    p.add_argument("--description", help="initial description (default: TODO placeholder)")
    p.add_argument("--dir", type=Path, default=ROOT / "skills", help="skills directory (default: ./skills)")
    a = p.parse_args()

    for what, value in (("category", a.category), ("skill name", a.name)):
        errs = validate.name_errors(value)
        if errs:
            sys.exit("error: invalid %s '%s':\n  - %s" % (what, value, "\n  - ".join(errs)))
    if a.description and "\n" in a.description:
        sys.exit("error: --description must be a single line")
    template = ROOT / "templates" / "skill-template.md"
    if not template.is_file():
        sys.exit(f"error: template not found: {template}")
    target = a.dir / a.category / a.name
    if target.exists():
        sys.exit(f"error: {target} already exists; refusing to overwrite")

    text = template.read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->\n?", "", text, flags=re.S).replace("{{name}}", a.name)
    if a.description:
        # JSON string quoting is valid YAML double-quoted style
        import json
        text = re.sub(r"^description: .*$", lambda _: "description: " + json.dumps(a.description, ensure_ascii=False), text, count=1, flags=re.M)

    target.mkdir(parents=True)  # also creates a new category folder
    (target / "SKILL.md").write_text(text, encoding="utf-8")
    for r in ("scripts", "references", "assets"):
        if getattr(a, r):
            (target / r).mkdir()
            (target / r / ".gitkeep").touch()
    print(f"created {target}/SKILL.md")
    print("next: replace every TODO, then run:\n  python3 scripts/validate.py\n  python3 scripts/sync-plugin.py\n  npx changeset")


if __name__ == "__main__":
    main()
