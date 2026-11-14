# agent-skills

General-purpose Agent Skills (Agent Skills spec: `SKILL.md` + `references/` + `scripts/` + `assets/`), shared via the LiteLLM Skills Gateway.

This repo is the source of truth the LiteLLM gateway imports. A skill committed here publishes to the gateway on deploy.

## Scope

Only **general-purpose** skills live here — skills that do not depend on Agent Zero's internal tools (`code_execution_tool`, `office_artifact`, `text_editor`, `document_query`, `browser`, `computer_use_remote`, `skills_tool`, etc.). Agent-specific skills (about Agent Zero's own operation or its tools) stay in the Agent Zero repo and are not harvested.

## Current contents

- `ansible-j2-templates` — authoring/verifying Ansible Jinja2 templates (no A0 tool dependency).

The other harvested candidates (browser-*, office-*, host-*, document-query, calc/impress/writer, markdown-documents) were removed: they reference A0's internal tools, so they are A0-only, not general-purpose. The hub needs general-purpose skills authored from scratch or harvested from openclaw/hermes, not A0's tool-bound skills.

## Layout

```
<skill-name>/
├── SKILL.md      # name + description frontmatter, required
├── references/   # optional, loaded only when needed
├── scripts/      # optional deterministic helpers
└── assets/       # optional output resources/templates
```

## Source

Harvested from Agent Zero: `/a0/skills/`, `/a0/plugins/*/skills/`, `/a0/usr/plugins/honcho/skills/`. Agent-specific skills excluded.
