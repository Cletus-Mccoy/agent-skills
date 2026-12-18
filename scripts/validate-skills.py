#!/usr/bin/env python3
"""Validate agent-skills: general-purpose scope + SKILL.md frontmatter.

This repo is the source of truth the LiteLLM Skills Gateway imports. The hub must
hold only *general-purpose* skills. Skills that depend on a specific agent
runtime's internal tools (code_execution_tool, office_artifact, text_editor,
document_query, computer_use_remote, skills_tool, ...) are agent-bound and must
not be committed here. An earlier seed committed 16 skills, 15 of which were
agent-bound and had to be stripped. This check makes that mistake fail in CI
instead of reaching the gateway.

The rules live in validation-rules.yml at the repo root, not in this script: the
forbidden-tool list grows as skills are harvested from other agents. Edit the
config, not the code.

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
RULES_FILE = ROOT / "validation-rules.yml"


def load_rules():
    if not RULES_FILE.is_file():
        sys.stderr.write(f"missing rules file: {RULES_FILE}\n")
        raise SystemExit(2)
    try:
        raw = yaml.safe_load(RULES_FILE.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        sys.stderr.write(f"{RULES_FILE.name} is not valid YAML: {exc}\n")
        raise SystemExit(2)
    if not isinstance(raw, dict):
        sys.stderr.write(f"{RULES_FILE.name} must be a mapping\n")
        raise SystemExit(2)
    return {
        "required_keys": tuple(raw.get("required_keys") or ()),
        "forbidden_tools": tuple(raw.get("forbidden_tools") or ()),
        "exclude_dirs": set(raw.get("exclude_dirs") or ()),
        "third_party": raw.get("third_party") or {},
    }


def fail(skill, msg):
    return f"{skill}: {msg}"


def validate_provenance(skill_dir, meta, text, rules, body):
    """A skill may describe a third-party tool, never vendor its code.

    Mentioning a registered tool requires a matching `upstream` frontmatter
    entry carrying the registry's license, so attribution cannot silently drop.
    """
    errors = []
    upstream = meta.get("upstream") or []
    if not isinstance(upstream, list):
        return [fail(skill_dir.name, "frontmatter 'upstream' must be a list")]

    declared = {}
    for entry in upstream:
        if not isinstance(entry, dict):
            errors.append(fail(skill_dir.name, "each 'upstream' entry must be a mapping"))
            continue
        tool = str(entry.get("tool") or "").lower()
        if not tool:
            errors.append(fail(skill_dir.name, "'upstream' entry is missing 'tool'"))
            continue
        if tool not in rules["third_party"]:
            name = entry.get("tool")
            errors.append(
                fail(skill_dir.name, f"declares unknown third-party tool '{name}'")
            )
        declared[tool] = entry

    for tool, spec in rules["third_party"].items():
        if not isinstance(spec, dict):
            errors.append(fail(skill_dir.name, f"registry entry '{tool}' must be a mapping"))
            continue
        # A bare tool name is too generic to search for (e.g. 'arxiv' in a URL);
        # the registry can pin a more specific marker.
        needle = str(spec.get("marker") or tool)
        if needle.lower() not in body.lower():
            continue
        entry = declared.get(tool)
        if entry is None:
            errors.append(
                fail(skill_dir.name, f"uses third-party tool '{tool}' without an 'upstream' entry")
            )
            continue
        want = str(spec.get("license") or "").lower()
        got = str(entry.get("license") or "").lower()
        if want and got != want:
            errors.append(
                fail(skill_dir.name, f"'{tool}' license '{got}' != registry '{want}'")
            )

    return errors


def validate_skill(skill_dir, rules):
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

    for key in rules["required_keys"]:
        if not meta.get(key):
            errors.append(fail(skill_dir.name, f"frontmatter missing required key '{key}'"))

    name = meta.get("name")
    if name and name != skill_dir.name:
        errors.append(fail(skill_dir.name, f"frontmatter name '{name}' != directory '{skill_dir.name}'"))

    for tool in rules["forbidden_tools"]:
        if re.search(rf"\b{re.escape(tool)}\b", text):
            errors.append(
                fail(skill_dir.name, f"references agent-internal tool '{tool}'; not general-purpose")
            )

    # Provenance is judged on the prose, not the frontmatter: a skill's own
    # `name:` must not count as a dependency on itself.
    errors.extend(validate_provenance(skill_dir, meta, text, rules, text[m.end():]))

    return errors


def iter_skill_dirs(exclude_dirs):
    for child in sorted(ROOT.iterdir()):
        if child.is_dir() and not child.name.startswith(".") and child.name not in exclude_dirs:
            yield child


def main():
    rules = load_rules()
    skill_dirs = list(iter_skill_dirs(rules["exclude_dirs"]))
    if not skill_dirs:
        sys.stderr.write("no skill directories found\n")
        return 1

    all_errors = []
    for skill_dir in skill_dirs:
        errs = validate_skill(skill_dir, rules)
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
