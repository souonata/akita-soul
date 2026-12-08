#!/usr/bin/env python3
"""Install or refresh the always-on Akita Soul block in the global rules files.

Dry run by default: prints what would change and writes nothing.
    python3 -I install/install.py            # show the plan
    python3 -I install/install.py --apply    # write, after a timestamped backup
    python3 -I install/install.py --remove   # show removal; add --apply to do it

Targets, each only when its harness directory already exists:
    ~/.claude/CLAUDE.md   (Claude Code)
    ~/.codex/AGENTS.md    (Codex)

Only the text between the akita-soul:start and akita-soul:end markers is ever
replaced. Everything else in the file is left byte for byte as it was.
"""
from __future__ import annotations

import difflib
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOCK = ROOT / "build" / "pointer.md"
TARGETS = [Path.home() / ".claude" / "CLAUDE.md", Path.home() / ".codex" / "AGENTS.md"]
MARKED = re.compile(r"<!-- akita-soul:start.*?<!-- akita-soul:end -->\n?", re.S)


def planned(current: str, block: str, remove: bool) -> str:
    if remove:
        return re.sub(r"\n{3,}", "\n\n", MARKED.sub("", current)).rstrip("\n") + "\n"
    if MARKED.search(current):
        return MARKED.sub(lambda _: block, current, count=1)
    return (current.rstrip("\n") + "\n\n" if current.strip() else "") + block


def main() -> int:
    apply, remove = "--apply" in sys.argv, "--remove" in sys.argv
    if not BLOCK.exists():
        print("build/pointer.md is missing: run `python3 -I scripts/build.py` first")
        return 2
    block = BLOCK.read_text(encoding="utf-8").rstrip("\n") + "\n"
    stamp = time.strftime("%Y%m%d-%H%M%S")
    changed = 0
    for target in TARGETS:
        shown = "~/" + target.relative_to(Path.home()).as_posix()
        if not target.parent.exists():
            print(f"skip    {shown}: harness directory not present")
            continue
        current = target.read_text(encoding="utf-8") if target.exists() else ""
        new = planned(current, block, remove)
        if new == current:
            print(f"ok      {shown}: already up to date")
            continue
        changed += 1
        diff = list(difflib.unified_diff(current.splitlines(), new.splitlines(),
                                         "current", "planned", lineterm="", n=1))
        added = sum(1 for l in diff if l.startswith("+") and not l.startswith("+++"))
        gone = sum(1 for l in diff if l.startswith("-") and not l.startswith("---"))
        if not apply:
            print(f"would   {shown}: +{added} -{gone} lines")
            continue
        if target.exists():
            backup = target.with_name(f"{target.name}.bak-akita-soul-{stamp}")
            backup.write_text(current, encoding="utf-8")
            print(f"backup  {shown} -> {backup.name}")
        tmp = target.with_name(target.name + ".tmp-akita-soul")
        tmp.write_text(new, encoding="utf-8")
        tmp.replace(target)
        print(f"wrote   {shown}: +{added} -{gone} lines")
    if changed and not apply:
        print("\ndry run: nothing was written. Re-run with --apply to write.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
