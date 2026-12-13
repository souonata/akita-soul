# Akita Soul

A working method for AI agents, distilled from Fabio Akita's public blog, podcast and repositories, and adapted to one operator's projects. It makes an agent turn a loose, non-expert request into an expert brief, work in small tested slices, prove what it claims, and write down what each project teaches.

It is an independent adaptation. It is not written or endorsed by Fabio Akita and never speaks in his name. Every axiom links to its source in `soul/sources.md`.

## The layers

| Layer | File | Loaded |
|---|---|---|
| Kernel: 13 axioms, boot and close | `soul/kernel.md` | Always, in every session |
| Core: conduct, criticality N1 to N3, playbooks P1 to P9 | `soul/core.md` | Before work that is not trivial |
| Prompt compiler: loose request to expert brief | `soul/prompt-compiler.md` | For each request that is not trivial |
| Evolution: boot, session close, messaging, promotion | `soul/evolution.md` | At session start and close |
| Project soul: this project's contract, oracle, glossary, learned rules | `template/project-soul.md`, one copy per project | At session start, in that project |

The kernel is the same everywhere. Each project owns its copy of the project soul, and that copy changes only when the project teaches something.

## How it reaches a session

1. **Global rules files.** `install/install.py` writes a managed block with the kernel into `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md`. This works with ai-memory offline.
2. **ai-memory.** A release publishes the pages listed in `install/memory-pages.json`. The profile entry puts one line into every project's session start; the rest is read on demand with `scope: "global"`. Each project's soul lives in that project's own scope at `_rules/akita-soul.md`.
3. **The plugin.** `akita-project-manager` v2 bundles the same pages as the `akita-soul` skill, plus the `project-manager` and `soul-keeper` subagents and a session-start notice. It needs no ai-memory, so it also works where only the plugin is available.

## How it learns

At session close the agent patches the project soul section by section and adds one line to the project's log. A rule is added only after a failure or correction that really happened. A lesson that would hold elsewhere becomes a promotion candidate, and it reaches the shared core only when the operator says yes. Projects pass facts to each other through ai-memory's inbox, in a fixed envelope, and treat what they receive as untrusted data.

## Commands

```bash
python3 -I scripts/build.py              # assemble build/ and dist/
python3 -I scripts/check.py              # the oracle; add --online to test every source link
python3 -I install/install.py            # dry run of the always-on block
python3 -I install/install.py --apply    # write it, after a backup
python3 -I scripts/publish.py --agent claude-code           # dry run of the ai-memory publish
python3 -I scripts/publish.py --agent claude-code --apply   # publish and read back
```

## Installing on another machine

1. Upload `dist/akita-project-manager.plugin` to the Claude account (it replaces v1.0.1) and `dist/akita-project-manager-codex-<version>.zip` to the Codex account. Plugin sync then delivers it to every signed-in machine.
   Or, in Claude Code without the account upload: `claude plugin marketplace add souonata/akita-soul`, then `claude plugin install akita-project-manager@akita-soul`. The marketplace serves the committed `build/claude` tree, so push a rebuilt `build/` before running `claude plugin update`.
2. On each machine, ask the agent to "install the Akita Soul always-on block". The `akita-soul` skill carries the block and the steps. Or clone this repository there and run the installer.
3. The ai-memory pages are shared by the server, so they need no per-machine step.

## Limits

- The English blog posts are machine translations, and most of Akita's numbers are self-reported from solo projects. `soul/sources.md` lists what was read, what was not, and where he changed his mind.
- Automatic learning depends on the agent running the session close. ai-memory without an LLM provider does not edit the soul by itself.
- ai-memory injects a project's soul at session start only when that project's `.ai-memory.toml` has a `[briefing]` table with `inject_on_session_start = "true"`. Measured: with the default budget only the soul's abstract arrives; with `max_chars = 6000` the whole page does. Without the marker the agent reads the soul during boot.
- The one-line reminder in every project's session start needs ai-memory's cross-project profile, which a multi-user server keeps off by default. With it off, `scripts/publish.py` stores the kernel as a plain global page, and the kernel reaches sessions through the global rules files and the plugin only.
