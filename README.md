# agent-skills

General-purpose Agent Skills (Agent Skills spec: `SKILL.md` + `references/` + `scripts/` + `assets/`), shared via the LiteLLM Skills Gateway.

This repo is the source of truth the LiteLLM gateway imports. A skill committed here publishes to the gateway on deploy.

## Scope

Only **general-purpose** skills live here — skills that do not depend on any specific agent runtime's internal tools. Agent-specific skills (about an agent's own operation or tools) stay in that agent's repo and are not harvested.

## Current contents

Harvested from Hermes Agent (general-purpose only; Hermes-bound skills excluded):

- `arxiv` — search arXiv papers by keyword, author, category, or ID.
- `codebase-inspection` — inspect codebases with pygount: LOC, languages, ratios.
- `defuddle` — extract clean Markdown from HTML pages with Defuddle CLI.
- `docx` — create, read, edit, template, and review Word .docx files.
- `email-inbox-triage` — triage an inbox: prioritize threads, draft replies safely.
- `excalidraw` — hand-drawn Excalidraw JSON diagrams (arch, flow, seq).
- `huggingface-hub` — HuggingFace hf CLI: search/download/upload models, datasets.
- `humanizer` — humanize text: strip AI-isms and add real voice.
- `ocr-and-documents` — extract text from PDFs/scans (pymupdf, marker-pdf).
- `pdf` — PDF files: create, read, merge, fill, OCR, edit text.
- `powerpoint` — create, read, edit .pptx decks with python-pptx.
- `systematic-debugging` — 4-phase root cause debugging: understand bugs before fixing.
- `test-driven-development` — TDD: enforce RED-GREEN-REFACTOR, tests before code.
- `xlsx` — create, read, edit Excel .xlsx workbooks and CSVs.
- `youtube-content` — YouTube transcripts to summaries, threads, blogs.

Previously seeded:

- `ansible-j2-templates` — authoring/verifying Ansible Jinja2 templates.
- `ansible-role-layout`, `docker-compose-service-pattern`, `git-worktree-pr-flow` — authored general-purpose skills.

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
