---
name: ansible-role-layout
description: >-
  Structuring a reusable Ansible role and keeping it idempotent and lint-clean.
  Use when creating or refactoring a role: the directory layout, what belongs in
  defaults vs vars vs group_vars, task file organisation, handlers, meta
  dependencies, and the idempotency and check-mode rules a role must follow. Also
  covers why role fragments show false linter diagnostics. General-purpose; any
  Ansible 2.14+ control node.
license: MIT
compatibility:
  - ansible-core 2.14+
  - ansible-lint
metadata:
  area: ansible / role authoring
allowed-tools:
  - read_file
  - write_file
  - terminal
---

# Ansible role layout

A role is a self-contained unit of automation with a fixed directory shape. Get
the layout right and the role is reusable, testable, and idempotent; get it wrong
and variables leak, tasks re-run every time, and the linter fights you.

## The directory layout

```
roles/<name>/
├── defaults/main.yml      # lowest-priority vars, overridable by inventory
├── vars/main.yml          # highest-priority vars, role-owned, not overridden
├── tasks/main.yml         # entry point; includes the rest
├── tasks/<section>.yml    # imported task files (install, configure, ...)
├── handlers/main.yml      # handlers triggered by notify
├── meta/main.yml          # galaxy_info, dependencies, platforms
├── templates/             # .j2 files rendered with the template module
├── files/                 # static files copied as-is
├── library/               # custom modules (rare)
└── README.md              # defaults, required vars, example playbook
```

Only `defaults/`, `tasks/`, `handlers/`, and `meta/` are required. Add the others
as the role needs them.

## defaults vs vars — the rule that prevents bugs

Variable precedence trips up almost every new role. The two role-level files are
opposites:

- **`defaults/main.yml`** — lowest precedence. These are *suggestions* the
  inventory, `group_vars`, `host_vars`, or `-e` can override. Put every tunable
  here so a playbook can customise the role without editing it.
- **`vars/main.yml`** — very high precedence, *cannot* be overridden by inventory
  or `-e` (only `vars_prompt`/`include_vars` beat it). Use only for values the
  role itself must fix and never let a user change.

Rule of thumb: **anything a user might want to change goes in `defaults/`.** If it
is in `vars/` and someone complains they cannot override it, move it to
`defaults/`.

```yaml
# defaults/main.yml — overridable
app_port: 8080
app_user: app
app_home: /opt/app

# vars/main.yml — role-owned, do not override
app_config_dir: /etc/app      # path the package hardcodes; never change
```

## Task file organisation

`tasks/main.yml` is the entry point. Keep it short and `import_tasks` the
sections so the role reads top-to-bottom:

```yaml
# tasks/main.yml
- name: Include install
  ansible.builtin.import_tasks: install.yml

- name: Include configure
  ansible.builtin.import_tasks: configure.yml

- name: Include service
  ansible.builtin.import_tasks: service.yml
```

Use `import_tasks` for static inclusion (tasks are parsed up front, so tags and
`--check` apply to every task). Use `include_tasks` only when the set of tasks is
dynamic (a loop over a list of includes).

Always use fully-qualified module names (`ansible.builtin.copy`, not `copy`).
Bare names are deprecated and fail ansible-lint.

## Idempotency — the core rule

A role must produce the same result whether run once or a hundred times, and
report `changed` only when something actually changed. The tools that give you
this for free:

- Use the dedicated modules (`copy`, `template`, `file`, `lineinfile`,
  `apt`/`package`) instead of `shell`/`command`. They are idempotent by design.
- When you must use `command`/`shell`, add a `creates:` or `removes:` guard, or a
  `changed_when:` that reflects reality:

```yaml
- name: Run a one-time init
  ansible.builtin.command: /opt/app/bin/init --yes
  args:
    creates: /opt/app/.initialized     # skip if already done
```

- Never `changed: true` by force to "make it work" — that hides real drift.

## Check mode must pass

A role that fails or behaves wrongly under `--check` is broken. Test it:

```bash
ansible-playbook -i inventory site.yml --check --diff
```

`--check` should report what *would* change and change nothing. Tasks that cannot
run in check mode (some `command` tasks) need `check_mode: false` only when safe,
and a `creates:` guard so they do not run twice.

## Handlers

Handlers run once at the end of the play, and only when a task `notify`s them.
Use them for "restart the service if its config changed" — never restart
unconditionally:

```yaml
# tasks/configure.yml
- name: Template the config
  ansible.builtin.template:
    src: app.conf.j2
    dest: /etc/app/app.conf
  notify: Restart app

# handlers/main.yml
- name: Restart app
  ansible.builtin.service:
    name: app
    state: restarted
```

The service restarts only when the templated config actually changed.

## meta/main.yml — dependencies

Declare role dependencies and supported platforms so the role is portable:

```yaml
# meta/main.yml
galaxy_info:
  role_name: app
  min_ansible_version: "2.14"
  platforms:
    - name: Debian
      versions: [bookworm]
dependencies: []
```

`dependencies:` lists other roles this one needs; they run first, once.

## Pitfalls

- **Tunables in `vars/`** — users cannot override them. Move to `defaults/`.
- **Bare module names** — `copy` instead of `ansible.builtin.copy` fails lint and
  is deprecated.
- **`shell`/`command` without a guard** — re-runs every time, breaks idempotency
  and `--check`. Add `creates:`/`removes:`/`changed_when:`.
- **Unconditional service restart** — restarts on every run even when nothing
  changed. Use `notify` + a handler.
- **`include_tasks` where `import_tags` was meant** — dynamic include does not
  apply tags to its tasks the same way; prefer `import_tasks` for static sections.
- **False linter diagnostics on role fragments** — ansible-lint and some LSPs
  treat `defaults/`, `tasks/`, `meta/` fragments as standalone plays and report
  "missing hosts/play". These are false positives; the role is valid. Confirm with
  `ansible-lint roles/<name>` and a real `--check` run, not the editor squiggle.
- **Secrets in `vars/` or templates** — put secrets in an encrypted var source and
  mark the task `no_log: true`; never commit plaintext credentials.
