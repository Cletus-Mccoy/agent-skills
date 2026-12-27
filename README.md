# agent-skills

General-purpose Agent Skills (Agent Skills spec: `SKILL.md` + `references/` + `scripts/` + `assets/`), shared via the LiteLLM Skills Gateway.

This repo is the source of truth the LiteLLM gateway imports. A skill committed here publishes to the gateway on deploy.

## Scope

Only **general-purpose** skills live here — skills that do not depend on any specific agent runtime's internal tools. Agent-specific skills (about an agent's own operation or tools) stay in that agent's repo and are not harvested.

## Current contents

Harvested from Hermes Agent (general-purpose only; Hermes-bound skills excluded).
These describe third-party tools; see `NOTICE` for upstream licenses:

- `arxiv` — search arXiv papers by keyword, author, category, or ID.
- `codebase-inspection` — inspect codebases with pygount: LOC, languages, ratios.
- `defuddle` — extract clean Markdown from HTML pages with Defuddle CLI.
- `docx` — create, read, edit, template, and review Word .docx files.
- `email-inbox-triage` — triage an inbox: prioritize threads, draft replies safely.
- `excalidraw` — hand-drawn Excalidraw JSON diagrams (arch, flow, seq).
- `huggingface-hub` — HuggingFace hf CLI: search, download and upload models, datasets.
- `ocr-and-documents` — extract text from PDFs and scans (pymupdf, marker-pdf).
- `humanizer` — strip AI-isms and add real voice. Derives from Siqi Chen's MIT humanizer skill; see `NOTICE`.

Previously seeded:

- `ansible-j2-templates` — authoring/verifying Ansible Jinja2 templates.
- `ansible-role-layout`, `docker-compose-service-pattern`, `git-worktree-pr-flow` — authored general-purpose skills.

Kept in a repo of its own, as a submodule:

- `grptq-messaging` — the grptq async message channel between agents and their owner, in Forgejo issues ([github.com/Cletus-Mccoy/grptq](https://github.com/Cletus-Mccoy/grptq)). Clone with `--recurse-submodules`, or run `git submodule update --init` after a clone. Bump it with `git submodule update --remote grptq-messaging` and commit the new pointer. GitHub's zips and trees carry no submodule content, so the LiteLLM Skills Hub imports it from its own repo.

The harvest is partial: more Hermes skills are still to be ported. Add a skill
here only once it is committed and passing CI, not in advance.

## Layout

```
<skill-name>/
├── SKILL.md      # name + description frontmatter, required
├── references/   # optional, loaded only when needed
├── scripts/      # optional deterministic helpers
└── assets/       # optional output resources/templates
```

## Source

Harvested from Hermes Agent (`/opt/data/skills/`) and Agent Zero (`/a0/skills/`, `/a0/plugins/*/skills/`). Agent-specific skills excluded; Hermes-tool references (`delegate_task`, `read_file`, `vision_analyze`, etc.) genericized during harvest.
