# Changelog

## [Unreleased]

### Added

- `.claude-plugin/marketplace.json` at the repository root, so Claude Code can install the plugin straight from this repository without uploading it to an account. Migration: run `claude plugin marketplace add souonata/akita-soul` and `claude plugin install akita-project-manager@akita-soul`. Verify with `claude plugin list`, which shows version 2.0.0 enabled. After a release is pushed, `claude plugin update akita-project-manager@akita-soul` picks it up.

## [2.0.0] - 2026-12-08

The Akita Project Manager becomes the Akita Soul. The plugin keeps its name, `akita-project-manager`, so it upgrades in place.

### Added

- Kernel of 13 axioms (A1 to A13), each traced to Akita's blog, podcast transcripts or repositories in `soul/sources.md`.
- Core: conduct rules, the N1 to N3 criticality scale, playbooks P1 to P9.
- Prompt compiler: a ten-step pipeline and six brief templates that turn a loose, non-expert request into an expert brief.
- Evolution protocol: boot, session close, learned rules, promotion, messaging between project souls, upgrade path.
- Project soul template: one evolving copy per project, stored in ai-memory at `_rules/akita-soul.md`.
- `akita-soul` skill, `soul-keeper` subagent, and a session-start notice in the Claude plugin.
- Always-on block for `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md`, with an installer that dry-runs by default.
- `scripts/check.py`, the oracle for the whole distribution.

### Changed

- The `akita-project-manager` skill and `project-manager` subagent keep their five-step workflow and now start from the project's soul.
- The plugin's display name is "Akita Soul".

### Migration

- **Upload the new plugin packages.** Replace v1.0.1 in the Claude account with `dist/akita-project-manager.plugin` and in the Codex account with the Codex zip. Verify: the plugin list shows 2.0.0 and the `akita-soul` skill appears.
- **Install the always-on block on each machine.** Run the installer or ask the agent to install it. Verify: a new session can recite axiom A3 without loading a skill.
- **Nothing to convert.** v1 stored no per-project data. The shared page `procedures/akita-project-manager.md` keeps its path and content, with a pointer to the soul added.
