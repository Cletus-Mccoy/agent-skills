# agent-skills

General-purpose Agent Skills (Agent Skills spec: `SKILL.md` + `references/` + `scripts/` + `assets/`), shared via the LiteLLM Skills Gateway.

This repo is the source of truth the LiteLLM gateway imports. A skill committed here publishes to the gateway on deploy.

## Scope

Only **general-purpose** skills live here. Agent-specific skills (about Agent Zero's own operation: `a0-*`, `build-skill`, `scheduled-tasks`, `setup-a0-cli`, `honcho`, `orchestrator`, `linux-desktop`, `commands-create-slash-command`) stay in the Agent Zero repo and are not harvested.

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
