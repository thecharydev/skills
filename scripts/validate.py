#!/usr/bin/env python3
"""Validate skills against the Agent Skills specification (https://agentskills.io/specification).

Usage: python3 scripts/validate.py [SKILLS_DIR]    (default: <repo>/skills)
Layout checked: SKILLS_DIR/<category>/<skill-name>/SKILL.md

Errors (spec violations) exit 1. Recommendations never affect the exit code.
Standard library only. The frontmatter reader supports the YAML subset skills
use (scalars, quoted strings, block scalars, one nested mapping) and rejects
anything else with an error rather than guessing.
"""
import os
import re
import sys
from pathlib import Path

MAX_NAME, MAX_DESC, MAX_COMPAT, MAX_BODY_LINES = 64, 1024, 500, 500
SPEC_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
PLAIN_NON_STRING = re.compile(r"^(true|false|yes|no|on|off|null|~|[-+]?(\d[\d_]*\.?\d*|\.\d+)(e[-+]?\d+)?|0x[0-9a-f]+)$", re.I)
KEY = re.compile(r"^([A-Za-z0-9_.-]+):(?:[ \t]+(.*))?$")


def name_errors(name):
    """Return spec violations for a skill name (empty list when valid)."""
    errs = []
    if not name or len(name) > MAX_NAME:
        errs.append(f"name must be 1-{MAX_NAME} characters (got {len(name)})")
    if name != name.lower() or not all(c.isalnum() or c == "-" for c in name):
        errs.append("name may only contain lowercase letters, digits and hyphens")
    if name.startswith("-") or name.endswith("-"):
        errs.append("name must not start or end with a hyphen")
    if "--" in name:
        errs.append("name must not contain consecutive hyphens")
    return errs


# --- minimal YAML subset -----------------------------------------------------

def _scalar(raw):
    """Return str for strings; bool/None/int for plain YAML non-strings (callers only check the type)."""
    raw = raw.strip()
    if raw[:1] == '"':
        m = re.match(r'^"((?:[^"\\]|\\.)*)"\s*(#.*)?$', raw)
        if not m:
            raise ValueError(f"malformed double-quoted string: {raw[:60]}")
        return re.sub(r"\\(.)", lambda x: {"n": "\n", "t": "\t"}.get(x.group(1), x.group(1)), m.group(1))
    if raw[:1] == "'":
        m = re.match(r"^'((?:[^']|'')*)'\s*(#.*)?$", raw)
        if not m:
            raise ValueError(f"malformed single-quoted string: {raw[:60]}")
        return m.group(1).replace("''", "'")
    if raw[:1] in "[{&*!%@`|>":
        raise ValueError(f"unsupported YAML construct '{raw[:1]}' (quote the value)")
    raw = re.sub(r"\s+#.*$", "", raw)
    if ": " in raw or raw.endswith(":"):
        raise ValueError(f"unquoted value contains ': ' (wrap it in quotes): {raw[:60]}")
    if raw in ("", "~") or PLAIN_NON_STRING.match(raw):
        return None if raw in ("", "~", "null") else 0  # non-string: number/bool/null
    return raw


def _block(lines, style):
    text = [l.strip() for l in lines]
    out = " ".join(t for t in text if t) if style.startswith(">") else "\n".join(text)
    return out if style.endswith("-") or not out else out + "\n"


def parse_yaml(text):
    """Parse the supported subset into a dict. Raises ValueError with a line number."""
    lines = text.split("\n")
    result, i = {}, 0
    while i < len(lines):
        line = lines[i]
        n = i + 1
        i += 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if "\t" in line[: len(line) - len(line.lstrip())]:
            raise ValueError(f"line {n}: tabs are not allowed for indentation")
        m = KEY.match(line)
        if not m:
            raise ValueError(f"line {n}: expected 'key: value', got: {line[:60]}")
        key, val = m.group(1), (m.group(2) or "").strip()
        if key in result:
            raise ValueError(f"line {n}: duplicate key '{key}'")
        child = []
        while i < len(lines) and (not lines[i].strip() or lines[i][:1] in " \t"):
            child.append(lines[i])
            i += 1
        while child and not child[-1].strip():
            child.pop()
        try:
            if re.match(r"^[|>][+-]?$", val):
                result[key] = _block(child, val)
            elif val == "" and child:
                sub = {}
                for c in child:
                    if not c.strip() or c.lstrip().startswith("#"):
                        continue
                    sm = KEY.match(c.strip())
                    if not sm or sm.group(1) in sub:
                        raise ValueError(f"line {n}: unsupported or duplicate entry under '{key}': {c.strip()[:60]}")
                    sub[sm.group(1)] = _scalar(sm.group(2) or "")
                result[key] = sub
            elif val == "":
                result[key] = None
            else:
                # plain/quoted scalar, possibly continued on indented lines
                if val[:1] not in "\"'" and child:
                    val = " ".join([val] + [c.strip() for c in child if c.strip()])
                result[key] = _scalar(val)
        except ValueError as e:
            raise ValueError(f"line {n}: {e}") from None
    return result


def split_frontmatter(text):
    text = text.lstrip("﻿").replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return None, text
    end = re.search(r"^---[ \t]*$", text[4:], re.M)
    if not end:
        return None, text
    return text[4:4 + end.start()], text[4 + end.end():]


# --- validation --------------------------------------------------------------

def check_refs(body, root):
    errs = []
    prose = re.sub(r"^(```|~~~).*?^\1[ \t]*$", "", body, flags=re.M | re.S)
    refs = set(re.findall(r"\]\(\s*<?([^)\s>]+)", prose))
    refs = {r for r in refs if not re.match(r"^([a-z][a-z0-9+.-]*:|#|/)", r, re.I)}
    refs |= set(re.findall(r"(?<![\w/.:-])((?:scripts|references|assets)/[\w./-]*\w)", prose))
    for ref in sorted(refs):
        path = (root / re.split(r"[#?]", ref)[0]).resolve()
        if not str(path).startswith(str(root.resolve()) + os.sep):
            errs.append(f"reference '{ref}' points outside the skill directory")
        elif not path.exists():
            errs.append(f"broken reference: '{ref}' does not exist")
    return errs


def validate_skill(d):
    """Return (errors, recommendations) for one skill directory."""
    errs, recs = [], []
    md = d / "SKILL.md"
    if not md.is_file():
        return ["missing SKILL.md"], recs
    fm, body = split_frontmatter(md.read_text(encoding="utf-8", errors="replace"))
    if fm is None:
        return ["SKILL.md must start with YAML frontmatter delimited by '---' lines"], recs
    try:
        meta = parse_yaml(fm)
    except ValueError as e:
        return [f"invalid YAML frontmatter: {e}"], recs

    name, desc = meta.get("name"), meta.get("description")
    if name is None:
        errs.append("missing required field: name")
    elif not isinstance(name, str):
        errs.append("name must be a string")
    else:
        errs += name_errors(name)
        if name != d.name:
            errs.append(f"name '{name}' does not match directory '{d.name}'")
    if desc is None or desc == "":
        errs.append("missing required field: description")
    elif not isinstance(desc, str):
        errs.append("description must be a string")
    else:
        desc = desc.strip()
        if len(desc) > MAX_DESC:
            errs.append(f"description exceeds {MAX_DESC} characters (got {len(desc)})")
        if len(desc) < 40 or "when" not in desc.lower():
            recs.append("description should say what the skill does and when to use it, with specific keywords")
    compat = meta.get("compatibility")
    if compat is not None and (not isinstance(compat, str) or not 1 <= len(compat) <= MAX_COMPAT):
        errs.append(f"compatibility must be a string of 1-{MAX_COMPAT} characters")
    for f in ("license", "allowed-tools"):
        if f in meta and not isinstance(meta[f], str):
            errs.append(f"{f} must be a string")
    mm = meta.get("metadata")
    if mm is not None:
        if not isinstance(mm, dict):
            errs.append("metadata must be a mapping of string keys to string values")
        else:
            for k, v in mm.items():
                if not isinstance(v, str):
                    errs.append(f"metadata.{k} must be a string (quote it, e.g. \"1.0\")")
    for f in ("author",):
        if not isinstance(mm, dict) or f not in mm:
            recs.append(f"metadata.{f} is missing (repository convention)")
    for k in meta:
        if k not in SPEC_FIELDS:
            recs.append(f"non-standard frontmatter field '{k}' (ignored or unsupported by some agents)")

    if not body.strip():
        errs.append("SKILL.md has no instructions after the frontmatter")
    else:
        errs += check_refs(body, d)
        n = len(body.strip().splitlines())
        if n > MAX_BODY_LINES:
            recs.append(f"SKILL.md body is {n} lines; keep it under {MAX_BODY_LINES} and move detail to references/")
        if re.search(r"\{\{|\bTODO\b", md.read_text(encoding="utf-8", errors="replace")):
            recs.append("unresolved placeholder or TODO text remains")
    return errs, recs


def validate_all(skills_dir):
    """Layout: skills/<category>/<name>/SKILL.md. Returns [(label, errors, recommendations)]."""
    skills_dir = Path(skills_dir)
    results, seen = [], {}
    if not skills_dir.is_dir():
        return [(skills_dir.name or str(skills_dir), [f"skills directory not found: {skills_dir}"], [])]

    def check(entry, label):
        errs, recs = validate_skill(entry)
        try:
            fm, _ = split_frontmatter((entry / "SKILL.md").read_text(encoding="utf-8", errors="replace"))
            n = parse_yaml(fm).get("name") if fm else None
        except (OSError, ValueError):
            n = None
        if isinstance(n, str):
            if n.lower() in seen:
                errs.append(f"duplicate skill name '{n}' (also in '{seen[n.lower()]}')")
            seen.setdefault(n.lower(), label)
        results.append((label, errs, recs))

    for cat in sorted(skills_dir.iterdir()):
        if cat.name.startswith("."):
            continue
        if not cat.is_dir():
            results.append((cat.name, [], ["only category folders belong in skills/"]))
        elif (cat / "SKILL.md").exists():
            results.append((cat.name, ["a skill must live in a category folder: skills/<category>/<name>/"], []))
        else:
            if name_errors(cat.name):
                results.append((cat.name, ["category folder name: " + e for e in name_errors(cat.name)], []))
            for entry in sorted(cat.iterdir()):
                if entry.name.startswith("."):
                    continue
                if entry.is_dir():
                    check(entry, f"{cat.name}/{entry.name}")
                else:
                    results.append((f"{cat.name}/{entry.name}", [], ["only skill folders belong in a category folder"]))
    return results


def main(argv):
    if len(argv) > 2 or argv[1:] in (["-h"], ["--help"]):
        print(__doc__)
        return 2
    root = Path(argv[1]) if len(argv) == 2 else Path(__file__).resolve().parent.parent / "skills"
    gha = os.environ.get("GITHUB_ACTIONS") == "true"
    results = validate_all(root)
    n_err = n_rec = 0
    for name, errs, recs in results:
        for lvl, items in (("error", errs), ("recommendation", recs)):
            for msg in items:
                print(f"{lvl.upper():15} {name}: {msg}")
                if gha:
                    print(f"::{'error' if lvl == 'error' else 'warning'} file={root}/{name}::{msg}")
        n_err, n_rec = n_err + len(errs), n_rec + len(recs)
    print(f"\n{len(results)} skill(s) checked: {n_err} error(s), {n_rec} recommendation(s)")
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
