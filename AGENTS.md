# AGENTS.md: akita-soul

The canonical rules for any agent working in this repository. `CLAUDE.md` only imports this file.

## What this is

The source of the Akita Soul: a kernel of axioms, a core of conduct rules and playbooks, a prompt compiler, an evolution protocol and a per-project template, plus the plugin and the installer that carry them. It is prose that other agents obey in every project, so a careless edit here changes behaviour everywhere. It is not Fabio Akita's work and must never read as if he wrote it.

## Commands

```bash
python3 -I scripts/build.py              # assemble build/ and dist/ from the sources
python3 -I scripts/check.py              # every check must pass before a change is done
python3 -I scripts/check.py --online     # also fetch every link in soul/sources.md
python3 -I install/install.py            # dry run of the always-on block (add --apply to write)
python3 -I scripts/publish.py --agent <name>   # dry run of the ai-memory publish (add --apply)
```

## Layout

```
VERSION                  the one place the version lives
soul/                    kernel, core, prompt compiler, evolution, sources (canonical text)
template/                the project soul every project copies
skills/ agents/ hooks/   plugin components shared by Claude and Codex
plugin/<harness>/        manifests only
install/                 always-on block, ai-memory page manifest, installer
scripts/                 build.py and check.py
build/ dist/             derived output, ignored by git
```

## Invariants

1. **`VERSION` is the only place the version lives.** Every manifest and page takes it at build time, because a version surface bumped by hand is the one that gets forgotten.
2. **Never edit `build/` or `dist/`.** They are derived, and the next build overwrites them.
3. **Every axiom has a row in `soul/sources.md`.** An axiom nobody can trace is an opinion, and the check fails on it.
4. **The kernel stays inside its budget.** It rides in every session of every project; each line costs context everywhere. Move detail to the core.
5. **Paraphrase, never copy.** No article or transcript text enters the repository. Link to it.
6. **The soul never claims to be the person.** No first-person Akita, no view attributed to him that the sources do not show.
7. **Nothing private in a distributable.** No home paths, addresses, tokens or account names in anything that ends up in `build/`.
8. **A release never rewrites a project's soul.** Template changes are additive and are offered to projects through the upgrade path in `soul/evolution.md`.
9. **The core changes only on the operator's yes.** Lessons arrive through the promotion steps, with evidence.
10. **A rule is added after a failure that happened.** Not after a guess, a one-off error or a hunch.

## Conventions

- Rules are a bold imperative and one sentence of reason. Playbooks are numbered steps.
- Plain words. The readers are agents and a human who is studying, not an expert audience.
- A change to behaviour updates `CHANGELOG.md` in the same commit, with a migration note that says what to do and how to verify it.

## Release

1. Edit `VERSION` and `CHANGELOG.md`.
2. `python3 -I scripts/build.py && python3 -I scripts/check.py --online` must pass.
3. Blind-test any change to the text: give a fresh agent only `build/claude/akita-project-manager` and two loose requests in a sample project, then fix what it reports as unclear. The author cannot see the gaps in their own text.
4. Commit. Tag only when the operator asks.
5. Fold the approved amendments into the core, then publish with `scripts/publish.py --apply`. It writes `build/memory/` to ai-memory from the files, with the metadata in `install/memory-pages.json`, and reads every page back. Never retype a page into a tool call.
6. Hand `dist/` to the operator for upload. Uploading to an account is the operator's action.
7. Show the installer's dry run and ask before applying it. The harness lets an agent edit the global rules files only after the operator's explicit yes in the conversation, and that is the right default.
