#!/usr/bin/env python3
"""Keep the plugin manifests in step with skills/ and package.json.

Usage: python3 scripts/sync-plugin.py [--check] [--root DIR]

Rewrites .claude-plugin/plugin.json ("version", "skills") and
.claude-plugin/marketplace.json (plugin "version"). --check changes nothing and
exits 1 if either file is out of date. Run it after adding, moving or removing a
skill, and after `npm run version`.
"""
import argparse
import json
import sys
from pathlib import Path


def expected(root):
    version = json.loads((root / "package.json").read_text())["version"]
    skills = sorted(
        f"./skills/{p.parent.parent.name}/{p.parent.name}"
        for p in (root / "skills").glob("*/*/SKILL.md")
        if not p.parent.parent.name.startswith(".")
    )
    plugin = json.loads((root / ".claude-plugin/plugin.json").read_text())
    plugin.update(version=version, skills=skills)
    market = json.loads((root / ".claude-plugin/marketplace.json").read_text())
    for entry in market["plugins"]:
        entry["version"] = version
    return {".claude-plugin/plugin.json": plugin, ".claude-plugin/marketplace.json": market}


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--check", action="store_true", help="report drift instead of writing")
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    a = p.parse_args()
    stale = []
    for rel, data in expected(a.root).items():
        text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        f = a.root / rel
        if f.read_text() != text:
            stale.append(rel)
            if not a.check:
                f.write_text(text)
    if stale and a.check:
        sys.exit("out of date: %s\nrun: python3 scripts/sync-plugin.py" % ", ".join(stale))
    print(("updated " + ", ".join(stale)) if stale else "plugin manifests in sync")


if __name__ == "__main__":
    main()
