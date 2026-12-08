#!/usr/bin/env python3
"""Assemble every distributable from the canonical sources.

Single sources of truth:
  VERSION                  the one place the version lives
  soul/*.md                kernel, core, prompt compiler, evolution, sources
  template/project-soul.md the per-project copy
  skills/, agents/, hooks/ plugin components shared by both harnesses
  plugin/<harness>/        manifests only

Outputs (all derived, never edited by hand):
  build/claude/akita-project-manager/   Claude plugin tree
  build/codex/akita-project-manager/    Codex plugin tree
  build/pointer.md                      always-loaded block for global rule files
  build/memory/<path>                   pages to publish to ai-memory
  dist/*.plugin, dist/*.zip             uploadable packages

Run: python3 -I scripts/build.py
"""
from __future__ import annotations

import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
DIST = ROOT / "dist"
PLUGIN_NAME = "akita-project-manager"
KERNEL_MARK = "<!-- KERNEL -->"
VERSION_MARK = "@VERSION@"

# canonical file -> name inside skills/akita-soul/references/
REFERENCES = {
    "soul/core.md": "core.md",
    "soul/prompt-compiler.md": "prompt-compiler.md",
    "soul/evolution.md": "evolution.md",
    "soul/sources.md": "sources.md",
    "template/project-soul.md": "project-soul-template.md",
}


def version() -> str:
    return (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def kernel_body() -> str:
    """Kernel without its H1, so it can be embedded under another heading."""
    lines = (ROOT / "soul/kernel.md").read_text(encoding="utf-8").splitlines()
    while lines and (lines[0].startswith("# ") or not lines[0].strip()):
        lines.pop(0)
    return "\n".join(lines).strip()


def render(text: str) -> str:
    return text.replace(KERNEL_MARK, kernel_body()).replace(VERSION_MARK, version())


def emit(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix in {".md", ".json", ".yaml", ".yml", ".toml", ".txt"}:
        dst.write_text(render(src.read_text(encoding="utf-8")), encoding="utf-8")
    else:
        shutil.copyfile(src, dst)


def emit_tree(src_dir: Path, dst_dir: Path) -> None:
    for src in sorted(p for p in src_dir.rglob("*") if p.is_file()):
        emit(src, dst_dir / src.relative_to(src_dir))


def assemble_plugin(harness: str) -> Path:
    out = BUILD / harness / PLUGIN_NAME
    emit_tree(ROOT / "skills", out / "skills")
    refs = out / "skills" / "akita-soul" / "references"
    for src, name in REFERENCES.items():
        emit(ROOT / src, refs / name)
    emit(ROOT / "soul/kernel.md", refs / "kernel.md")
    emit(ROOT / "install/pointer.md", refs / "pointer.md")
    emit(ROOT / "README.md", out / "README.md")
    if harness == "claude":
        emit_tree(ROOT / "agents", out / "agents")
        emit_tree(ROOT / "hooks", out / "hooks")
        emit(ROOT / "plugin/claude/plugin.json", out / ".claude-plugin/plugin.json")
    else:
        emit(ROOT / "plugin/codex/codex-plugin.json", out / ".codex-plugin/plugin.json")
        emit(ROOT / "plugin/codex/plugin.json", out / "plugin.json")
        for skill in sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir()):
            meta = ROOT / "plugin/codex" / f"openai-{skill}.yaml"
            if meta.exists():
                emit(meta, out / "skills" / skill / "agents" / "openai.yaml")
    return out


def assemble_memory() -> None:
    manifest = json.loads((ROOT / "install/memory-pages.json").read_text(encoding="utf-8"))
    for page in manifest["pages"]:
        emit(ROOT / page["file"], BUILD / "memory" / page["scope"] / page["path"])


def package(tree: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(p for p in tree.rglob("*") if p.is_file()):
            zf.write(path, path.relative_to(tree).as_posix())


def main() -> int:
    if BUILD.exists():
        shutil.rmtree(BUILD)
    claude = assemble_plugin("claude")
    codex = assemble_plugin("codex")
    emit(ROOT / "install/pointer.md", BUILD / "pointer.md")
    assemble_memory()
    v = version()
    package(claude, DIST / f"{PLUGIN_NAME}.plugin")
    package(codex, DIST / f"{PLUGIN_NAME}-codex-{v}.zip")
    print(f"built akita-soul {v}")
    for path in (claude, codex, BUILD / "pointer.md", BUILD / "memory", DIST):
        print("  ", path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
