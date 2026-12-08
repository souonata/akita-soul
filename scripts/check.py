#!/usr/bin/env python3
"""Oracle for the Akita Soul distribution. Exit 0 only when every check passes.

Run: python3 -I scripts/build.py && python3 -I scripts/check.py
     (--no-cli skips `claude plugin validate` when the CLI is not installed)

Each check guards one way the soul has gone, or could go, quietly wrong:
an axiom nobody can trace to a source, a kernel too long to stay loaded,
a plugin copy that drifted from the canonical text, a version surface that
was not bumped, private machine details leaking into an uploaded package.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
DIST = ROOT / "dist"
PLUGIN = "akita-project-manager"

KERNEL_MAX_CHARS = 4200       # always-loaded budget: the kernel rides in every session
PROFILE_LINE_MAX_BYTES = 240  # ai-memory truncates a profile digest statement here
PROJECT_SOUL_MAX_CHARS = 4000 # ai-memory's default session-start brief budget
SKILL_MAX_WORDS = 3000

REQUIRED_HEADINGS = {
    "soul/core.md": ["## Conduct", "## Playbooks", "## Criticality", "## Done"],
    "soul/prompt-compiler.md": ["## Pipeline", "## Brief templates", "## Speaking to a non-expert"],
    "soul/evolution.md": ["## Boot", "## Session close", "## Learned rules",
                          "## Promotion", "## Messaging between project souls", "## Upgrade path"],
    "template/project-soul.md": ["## Identity", "## Contract", "## Oracle", "## Glossary",
                                 "## Working agreements", "## Learned rules", "## Lineage"],
}
REQUIRED_PLACEHOLDERS = {"PROJECT", "WORKSPACE", "CORE_VERSION", "DATE", "MACHINE", "AGENT"}
SOURCE_HOSTS = {"akitaonrails.com", "www.akitaonrails.com", "ailair.akitaonrails.com",
                "github.com", "www.youtube.com", "open.spotify.com",
                "themakitachronicles.com", "blog.themakitachronicles.com"}
PRIVATE_PATTERNS = [r"/home/[a-z]", r"/Users/[A-Za-z]", r"[\w.+-]+@(gmail|hotmail|outlook|yahoo)\.",
                    r"\b100\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", r"\bsk-[A-Za-z0-9]{8,}", r"\baim_[A-Za-z0-9]{8,}"]

failures: list[str] = []
passed = 0


def check(name: str, ok: bool, detail: str = "") -> None:
    global passed
    if ok:
        passed += 1
    else:
        failures.append(f"{name}: {detail}" if detail else name)


def read(rel: str) -> str:
    path = ROOT / rel
    return path.read_text(encoding="utf-8") if path.exists() else ""


def frontmatter(text: str) -> dict[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}
    out: dict[str, str] = {}
    key = None
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if km:
            key = km.group(1)
            out[key] = km.group(2)
        elif key:
            out[key] += "\n" + line
    return out


def version() -> str:
    return read("VERSION").strip()


def check_sources() -> None:
    v = version()
    check("VERSION is semver", bool(re.fullmatch(r"\d+\.\d+\.\d+", v)), repr(v))

    kernel = read("soul/kernel.md")
    check("kernel exists", bool(kernel))
    check("kernel fits the always-loaded budget", len(kernel) <= KERNEL_MAX_CHARS,
          f"{len(kernel)} > {KERNEL_MAX_CHARS} chars")
    axioms = re.findall(r"\*\*(A\d+)\b", kernel)
    check("kernel has 8-14 axioms", 8 <= len(axioms) <= 14, f"found {len(axioms)}")
    check("axiom ids are unique and sequential",
          axioms == [f"A{i}" for i in range(1, len(axioms) + 1)], str(axioms))
    check("kernel says it is not the person",
          "not Fabio Akita" in kernel or "not Akita" in kernel)
    check("kernel names the precedence of user and repository rules",
          "repository" in kernel.lower() and "user" in kernel.lower())

    sources = read("soul/sources.md")
    for ax in axioms:
        check(f"{ax} is traceable in sources.md", bool(re.search(rf"\b{ax}\b", sources)))
    cited = set(re.findall(r"\b(A\d+)\b", sources))
    check("sources.md cites only axioms that exist", cited <= set(axioms),
          str(sorted(cited - set(axioms))))
    urls = re.findall(r"\]\((https?://[^)\s]+)\)", sources)
    check("sources.md has links", len(urls) >= 10, f"{len(urls)} links")
    bad = sorted({urlparse(u).hostname or "" for u in urls} - SOURCE_HOSTS)
    check("every source link is on a known host", not bad, str(bad))

    for rel, headings in REQUIRED_HEADINGS.items():
        text = read(rel)
        check(f"{rel} exists", bool(text))
        for h in headings:
            check(f"{rel} has '{h}'", bool(re.search(rf"^{re.escape(h)}\b", text, re.M)))

    template = read("template/project-soul.md")
    placeholders = set(re.findall(r"\{\{([^}]*)\}\}", template))
    check("template placeholders are UPPER_SNAKE",
          all(re.fullmatch(r"[A-Z][A-Z0-9_]*", p) for p in placeholders), str(sorted(placeholders)))
    check("template carries the required placeholders", REQUIRED_PLACEHOLDERS <= placeholders,
          str(sorted(REQUIRED_PLACEHOLDERS - placeholders)))
    check("template fits ai-memory's session-start brief", len(template) <= PROJECT_SOUL_MAX_CHARS,
          f"{len(template)} > {PROJECT_SOUL_MAX_CHARS} chars")

    manifest = json.loads(read("install/memory-pages.json") or '{"pages": []}')
    seen: set[tuple[str, str]] = set()
    for page in manifest["pages"]:
        key = (page["scope"], page["path"])
        check(f"memory page {key} is unique", key not in seen)
        seen.add(key)
        check(f"memory page source {page['file']} exists", (ROOT / page["file"]).exists())
        abstract = page.get("abstract", "")
        check(f"memory page {page['path']} has an abstract", bool(abstract))
        limit = PROFILE_LINE_MAX_BYTES if page["scope"] == "profile" else 1024
        check(f"memory page {page['path']} abstract within {limit} bytes",
              len(abstract.encode("utf-8")) <= limit, f"{len(abstract.encode('utf-8'))} bytes")
    check("memory manifest publishes a profile entry", any(s == "profile" for s, _ in seen))


def check_build() -> None:
    v = version()
    check("build/ exists (run scripts/build.py first)", BUILD.exists())
    if not BUILD.exists():
        return
    kernel_lines = [l for l in read("soul/kernel.md").splitlines()[1:] if l.strip()]

    for path in sorted(p for p in BUILD.rglob("*") if p.is_file()):
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(ROOT).as_posix()
        check(f"{rel} has no unrendered marker",
              "@VERSION@" not in text and "<!-- KERNEL -->" not in text)
        for pat in PRIVATE_PATTERNS:
            m = re.search(pat, text)
            check(f"{rel} leaks nothing private", m is None, f"matched {pat!r}")

    claude = BUILD / "claude" / PLUGIN
    codex = BUILD / "codex" / PLUGIN
    manifests = {
        "claude": claude / ".claude-plugin/plugin.json",
        "codex": codex / ".codex-plugin/plugin.json",
        "codex-root": codex / "plugin.json",
    }
    for label, path in manifests.items():
        check(f"{label} manifest exists", path.exists())
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            check(f"{label} manifest name", data.get("name") == PLUGIN, str(data.get("name")))
            check(f"{label} manifest version == VERSION", data.get("version") == v,
                  f"{data.get('version')} != {v}")

    for tree in (claude, codex):
        label = tree.parent.name
        refs = tree / "skills/akita-soul/references"
        for src, name in {"soul/core.md": "core.md", "soul/prompt-compiler.md": "prompt-compiler.md",
                          "soul/evolution.md": "evolution.md", "soul/sources.md": "sources.md",
                          "template/project-soul.md": "project-soul-template.md"}.items():
            built = refs / name
            want = read(src).replace("@VERSION@", v)
            check(f"{label}: {name} matches {src}",
                  built.exists() and built.read_text(encoding="utf-8") == want)
        for skill_dir in sorted(p for p in (tree / "skills").iterdir() if p.is_dir()):
            skill = skill_dir / "SKILL.md"
            check(f"{label}: {skill_dir.name}/SKILL.md exists", skill.exists())
            if not skill.exists():
                continue
            text = skill.read_text(encoding="utf-8")
            fm = frontmatter(text)
            check(f"{label}: {skill_dir.name} frontmatter name", fm.get("name") == skill_dir.name,
                  str(fm.get("name")))
            check(f"{label}: {skill_dir.name} has a description", len(fm.get("description", "")) > 40)
            check(f"{label}: {skill_dir.name} under {SKILL_MAX_WORDS} words",
                  len(text.split()) < SKILL_MAX_WORDS, str(len(text.split())))
            for link in re.findall(r"\]\((references/[^)#\s]+)", text):
                check(f"{label}: {skill_dir.name} link {link} resolves", (skill_dir / link).exists())
        soul_skill = (tree / "skills/akita-soul/SKILL.md").read_text(encoding="utf-8") \
            if (tree / "skills/akita-soul/SKILL.md").exists() else ""
        check(f"{label}: akita-soul skill embeds the whole kernel",
              all(l in soul_skill for l in kernel_lines))

    for agent in sorted((claude / "agents").glob("*.md")) if (claude / "agents").exists() else []:
        fm = frontmatter(agent.read_text(encoding="utf-8"))
        for field in ("name", "description", "model", "color"):
            check(f"agent {agent.name} has {field}", bool(fm.get(field)))
        check(f"agent {agent.name} name matches file", fm.get("name") == agent.stem)

    hooks = claude / "hooks/hooks.json"
    check("claude hooks.json exists", hooks.exists())
    if hooks.exists():
        data = json.loads(hooks.read_text(encoding="utf-8"))
        events = data.get("hooks", data)
        check("hooks declare SessionStart", "SessionStart" in events)
        for ref in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", hooks.read_text(encoding="utf-8")):
            check(f"hook target {ref} exists", (claude / ref).exists())
        check("hooks use no absolute path",
              not re.search(r'"command":\s*"[^"]*(?<![}\w])/(home|usr|opt|Users)/', hooks.read_text()))

    pointer = (BUILD / "pointer.md").read_text(encoding="utf-8") if (BUILD / "pointer.md").exists() else ""
    check("pointer has start and end markers",
          "<!-- akita-soul:start" in pointer and "<!-- akita-soul:end -->" in pointer)
    check("pointer embeds the whole kernel", all(l in pointer for l in kernel_lines))
    check("pointer names its version", f"v{v}" in pointer)

    for name in (f"{PLUGIN}.plugin", f"{PLUGIN}-codex-{v}.zip"):
        pkg = DIST / name
        check(f"dist/{name} exists", pkg.exists())
        if pkg.exists():
            with zipfile.ZipFile(pkg) as zf:
                names = zf.namelist()
                check(f"dist/{name} is a sound zip", zf.testzip() is None)
            want = ".claude-plugin/plugin.json" if name.endswith(".plugin") else ".codex-plugin/plugin.json"
            check(f"dist/{name} has its manifest at the root", want in names)


def check_cli() -> None:
    tree = BUILD / "claude" / PLUGIN
    try:
        res = subprocess.run(["claude", "plugin", "validate", str(tree)],
                             capture_output=True, text=True, timeout=120)
    except FileNotFoundError:
        check("claude CLI available for `plugin validate` (or pass --no-cli)", False)
        return
    except subprocess.TimeoutExpired:
        check("claude plugin validate finished in 120s", False)
        return
    check("claude plugin validate passes", res.returncode == 0,
          (res.stdout + res.stderr).strip()[-600:])


def check_online() -> None:
    """Every source link must resolve: a dead citation is an untraceable axiom."""
    urls = sorted(set(re.findall(r"\]\((https?://[^)\s]+)\)", read("soul/sources.md")
                                 + read("skills/akita-project-manager/references/akitaonrails.md"))))
    for url in urls:
        try:
            res = subprocess.run(["curl", "-sL", "-m", "40", "-o", "/dev/null", "-w", "%{http_code}",
                                  "-A", "Mozilla/5.0 (X11; Linux x86_64) link-check", url],
                                 capture_output=True, text=True, timeout=60)
            code = res.stdout.strip()
        except (FileNotFoundError, subprocess.TimeoutExpired):
            code = "no-response"
        check(f"link resolves: {url}", code == "200", f"HTTP {code}")
    print(f"checked {len(urls)} links online")


def main() -> int:
    check_sources()
    check_build()
    if "--no-cli" not in sys.argv:
        check_cli()
    if "--online" in sys.argv:
        check_online()
    for f in failures:
        print("FAIL", f)
    print(f"\n{passed} passed, {len(failures)} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
