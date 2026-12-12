#!/usr/bin/env python3
"""Validate agent-skills: general-purpose scope + SKILL.md frontmatter.

This repo is the source of truth the LiteLLM Skills Gateway imports. The hub must
hold only *general-purpose* skills. Skills that depend on Agent Zero's internal
tools (code_execution_tool, office_artifact, text_editor, document_query, browser,
computer_use_remote, skills_tool, ...) are A0-only and must not be committed here.
An earlier seed committed 16 skills, 15 of which were A0-bound and had to be
stripped. This check makes that mistake fail in CI instead of reaching the gateway.

Exit 0 when every skill passes, non-zero otherwise. No third-party deps beyond
PyYAML, which the runner provides.
"""
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - runner installs pyyaml
    sys.stderr.write("pyyaml is required: pip install pyyaml\n")
    raise SystemExit(2)

ROOT = Path(__file__).resolve().parent.parent

# Tools that belong to Agent Zero's runtime, not to a general-purpose skill.
# A skill that names any of these is A0-only and stays out of this repo.
A0_TOOLS = [
    "code_execution_tool",
    "office_artifact",
    "text_editor",
    "document_query",
    "computer_use_remote",
    "skills_tool",
    "honcho_memory",
    "call_subordinate",
    "notify_user",
    "a2a_chat",
    "search_engine",
    "scheduler",
]

# Frontmatter keys a skill must declare.
REQUIRED_KEYS = ("name", "description")


def fail(skill, msg):
    return f"{skill}: {msg}"


def validate_skill(skill_dir):
    errors = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [fail(skill_dir.name, "missing SKILL.md")]

    text = skill_md.read_text(encoding="utf-8")

    m = re.match(r"\A---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if not m:
        return [fail(skill_dir.name, "missing or malformed YAML frontmatter (--- block)")]

    try:
        meta = yaml.safe_load(m.group(1))
    except yaml.YAMLError as exc:
        return [fail(skill_dir.name, f"frontmatter is not valid YAML: {exc}")]

    if not isinstance(meta, dict):
        return [fail(skill_dir.name, "frontmatter must be a mapping")]

    for key in REQUIRED_KEYS:
        if not meta.get(key):
            errors.append(fail(skill_dir.name, f"frontmatter missing required key '{key}'"))

    name = meta.get("name")
    if name and name != skill_dir.name:
        errors.append(fail(skill_dir.name, f"frontmatter name '{name}' != directory '{skill_dir.name}'"))

    body = text[m.end():]
    for tool in A0_TOOLS:
        if re.search(rf"\b{re.escape(tool)}\b", text):
            errors.append(
                fail(skill_dir.name, f"references A0-internal tool '{tool}'; not general-purpose")
            )

    return errors


def iter_skill_dirs():
    for child in sorted(ROOT.iterdir()):
        if child.is_dir() and not child.name.startswith(".") and child.name != "scripts":
            yield child


def main():
    skill_dirs = list(iter_skill_dirs())
    if not skill_dirs:
        sys.stderr.write("no skill directories found\n")
        return 1

    all_errors = []
    for skill_dir in skill_dirs:
        errs = validate_skill(skill_dir)
        if errs:
            all_errors.extend(errs)
        else:
            print(f"ok: {skill_dir.name}")

    if all_errors:
        print()
        for e in all_errors:
            print(f"ERROR {e}")
        print(f"\n{len(all_errors)} error(s) across {len(skill_dirs)} skill dir(s)")
        return 1

    print(f"\n{len(skill_dirs)} skill(s) valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
