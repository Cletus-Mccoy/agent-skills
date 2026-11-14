---
name: ansible-j2-templates
description: >-
  Authoring and verifying Ansible Jinja2 (.j2) templates in the homelab-platform
  repo. Use when writing or editing a docker-compose.yml.j2, a service role
  template, or any .j2 that renders secrets/ports/MCP endpoints. Covers the
  port-binding block convention, the mcp_sidecars block shape, the secrets
  writing pattern, service_config vs all_services scoping, and how to actually
  render/verify a template with jinja2 before it goes in a PR.
license: MIT
compatibility:
  - Ansible (ansible-playbook), Python 3.12+
  - jinja2, pyyaml
metadata:
  repo: homelab-platform
  area: ansible / jinja2 templating
allowed-tools:
  - read_file
  - write_file
  - patch
  - terminal
  - search_files
---

# Ansible Jinja2 (.j2) templates — homelab-platform

This repo deploys Docker services via Ansible roles. Each service role renders a
`docker-compose.yml.j2` (and sometimes other `.j2`) and calls the shared Docker
deploy task. Templates use Jinja2. This skill covers the conventions agents get
wrong most often, plus how to verify a render without a live host.

## When to use

- Adding or editing a `templates/*.j2` in `playbooks/roles/service/service-<name>/`.
- Wiping/rewriting a service's compose block, port binding, or MCP sidecar.
- Any time you must be sure a `.j2` actually renders (no `jinja2 undefined`, no
  malformed YAML after render).

## The scoping model (the #1 source of bugs)

- `service_config` — the single service entry being deployed (from the host's
  `services.yml`). Use for this service's own ports/endpoints/mcp_sidecars.
- `all_services` — every service on every host, built in `post-deploy.yml`
  pre_tasks. Use ONLY when a template needs cross-host visibility (e.g. the MCP
  catalog). Never assume `all_services` is in scope for a plain role render.
- `service_composite_dir`, `service_name`, `service_stack`, `tailscale_ip`,
  `ansible_user` — host/role vars available in the role render.
- Role-intrinsic defaults live in `meta/service_defaults.yml` (folded in by the
  `with_service_defaults` filter); the inventory entry overrides them.

## Port binding — use the shared include, never hand-roll it

Do not write port-binding logic inline. Include the shared block, which resolves
bind-IP for port isolation (Ticky #256) and dual-binds `127.0.0.1` + the
tailscale IP:

```jinja
{% include 'docker/docker-ports-block.j2' %}
```

It consumes `service_config.endpoints[]` with `port`, `container_port`,
`access_control`, `bind_ip`, `protocol`, `url`, `skip_host_port`. For an MCP
sidecar port, bind it the same way (see below).

## The mcp_sidecars block shape

`mcp_sidecars` is a list in the service's `services.yml` entry; the role's
compose template reads `service_config.mcp_sidecars | first` and the catalog
templates (mcpo-config.json.j2 / continue-config.yaml.j2) consume every entry as
a **streamable-http** server:

```yaml
mcp_sidecars:
  - name: <catalog-name>
    container_port: 8767   # inside the container
    port: 8767            # host bind (drives the catalog URL)
    access_control:
      allowed_sources: [ tag:mcp-client ]
```

The catalog renders each as:
`"type": "streamable-http", "url": "http://<tailscale_ip>:<port>/mcp"`.
There is NO stdio path in the catalog — an MCP server MUST speak
streamable-http `/mcp` to be catalogued. (See the pitfall about stdio-only
servers.)

## Writing secrets — mode 0600, no_log

Never write a secret with a world-readable mode or without `no_log`. Roles that
need a secret on disk (e.g. `service-verify-server`, `service-homelab-agent`)
write it from a vault var into `<service_composite_dir>/secrets/`:

```yaml
- name: Write the service secret
  ansible.builtin.copy:
    content: "{{ some_vault_var }}"
    dest: "{{ service_composite_dir }}/secrets/NAME"
    mode: '0600'
  become: true
  no_log: true
```

## Verifying a template render (do this before every PR)

You cannot render against a live host; render locally with jinja2. The terminal
tool's lifecycle guard mis-fires on `uv pip install`/`uv venv` commands (a
pre-existing bug reading a script path with a null byte), so install jinja2
without those tokens in the command, or use a venv python directly.

1. Render the `.j2` with a representative `service_config` + `all_services`.
2. Pipe the result through `python -c 'import sys,yaml;yaml.safe_load(sys.stdin)'`
   to prove it is valid YAML after Jinja expansion.
3. Check for literal `undefined`, `None` where a value was expected, and
   unbalanced `{% %}`.

Example (from a venv that has jinja2 + pyyaml):

```bash
python - <<'PY'
import jinja2, yaml
src = open('docker-compose.yml.j2').read()
env = jinja2.Environment()
out = env.get_template(src).render(
    service_config={'name':'svc','endpoints':[{'port':9000,'container_port':9000,'container_port':9000}],'mcp_sidecars':[{'name':'svc','port':8767}]},
    service_name='svc', service_stack='svc', tailscale_ip='100.64.0.5',
    ansible_user='kaspe', all_services=[],
)
print(out)
yaml.safe_load(out)   # raises if not valid YAML
print("OK")
PY
```

## Pitfalls

- **Stdio-only MCP servers can't be catalogued.** The catalog is streamable-http
  only. A server that speaks MCP only over stdio (a stdio-only skills server, say) needs a
  stdio->http bridge sidecar; without one it will not appear in mcpo/continue/
  vscode-mcp regardless of what you put in `mcp_sidecars`.
- **`host.docker.internal` is broken on the TrueNAS Docker host** — the catalog
  resolves same-host targets via `tailscale_ip` (fallback `local_ip`), never
  `host.docker.internal`.
- **Rendered compose is `0640 root`** (Ticky #413) because it embeds secrets;
  don't "fix" it to `0644`.
- **Never hardcode an image tag in a template** — reference a `*_image` /
  `*_version` var from `defaults/main.yml`.
- **LSP "Missing property hosts / play" diagnostics on role fragments
  (defaults/ tasks/ meta) are false positives** — the linter treats role
  fragments as standalone plays. `verified: true` on the write is what matters.
