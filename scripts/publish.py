#!/usr/bin/env python3
"""Publish build/memory/ to ai-memory, byte for byte, and read every page back.

Dry run by default:
    python3 -I scripts/publish.py --agent claude-code           # show the plan
    python3 -I scripts/publish.py --agent claude-code --apply   # write and verify

It talks to the same MCP server the agent uses (the `ai-memory` entry of
~/.claude.json), so the pages take the server's normal write path: admission,
versioning and indexing. Pages come from files, never from retyped text.

Each page gets one attribution line (machine, agent, source commit), because
the operator's memory rule asks every entry to say where it was written.
A page whose stored body already matches is left alone, so re-running is safe.
"""
from __future__ import annotations

import json
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build" / "memory"


def server_command() -> list[str]:
    cfg = Path.home() / ".claude.json"
    if cfg.exists():
        entry = json.loads(cfg.read_text(encoding="utf-8")).get("mcpServers", {}).get("ai-memory")
        if entry and entry.get("command"):
            return [entry["command"], *entry.get("args", [])]
    return ["ai-memory", "mcp-bridge", "--server-url", "http://127.0.0.1:49374/mcp"]


class Mcp:
    def __init__(self, cmd: list[str]) -> None:
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
        self.next_id = 0
        self.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                    "clientInfo": {"name": "akita-soul-publish", "version": "1"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def send(self, msg: dict) -> None:
        assert self.proc.stdin is not None
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()

    def request(self, method: str, params: dict) -> dict:
        self.next_id += 1
        self.send({"jsonrpc": "2.0", "id": self.next_id, "method": method, "params": params})
        assert self.proc.stdout is not None
        while True:
            line = self.proc.stdout.readline()
            if not line:
                raise RuntimeError("the ai-memory MCP server closed the connection")
            msg = json.loads(line)
            if msg.get("id") == self.next_id:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg["result"]

    def tool(self, name: str, arguments: dict) -> tuple[bool, dict | str]:
        """Returns (ok, payload). A tool-level error comes back as (False, message).

        ai-memory reports a missing page as a JSON-RPC error, not as an isError
        result, so both shapes are folded into the same (False, message).
        """
        try:
            res = self.request("tools/call", {"name": name, "arguments": arguments})
        except RuntimeError as err:
            return False, str(err)
        text = "".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
        if res.get("isError"):
            return False, text
        if isinstance(res.get("structuredContent"), dict):
            return True, res["structuredContent"]
        try:
            return True, json.loads(text)
        except json.JSONDecodeError:
            return True, text

    def close(self) -> None:
        if self.proc.stdin:
            self.proc.stdin.close()
        try:
            self.proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.proc.kill()


def stored_path(page: dict) -> str:
    return f"profile/{page['path']}" if page["scope"] == "profile" else page["path"]


def read_back(mcp: Mcp, page: dict) -> tuple[str | None, str | None]:
    ok, payload = mcp.tool("memory_read_page", {"scope": "global", "path": stored_path(page),
                                                "max_chars": 64000})
    if not ok:
        if "not found" in str(payload).lower() or "no page" in str(payload).lower():
            return None, None
        raise RuntimeError(f"read {stored_path(page)}: {payload}")
    assert isinstance(payload, dict)
    return payload.get("body"), payload.get("page_id")


def main() -> int:
    apply = "--apply" in sys.argv
    agent = sys.argv[sys.argv.index("--agent") + 1] if "--agent" in sys.argv else "unknown"
    if not BUILD.exists():
        print("build/memory is missing: run `python3 -I scripts/build.py` first")
        return 2
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip() or "uncommitted"
    dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain"],
                           capture_output=True, text=True).stdout.strip()
    if apply and dirty:
        print("refusing to publish from a dirty tree: commit first, so the footer names real source")
        return 2
    footer = (f"\n\nRecorded {time.strftime('%Y-%m-%d')} by {agent} on {socket.gethostname()}. "
              f"Source: akita-soul repository v{version}, commit {commit}, built by scripts/build.py "
              f"and checked by scripts/check.py. Applies to every machine.\n")
    manifest = json.loads((ROOT / "install/memory-pages.json").read_text(encoding="utf-8"))

    mcp = Mcp(server_command())
    failures = 0
    try:
        for page in manifest["pages"]:
            body = (BUILD / page["scope"] / page["path"]).read_text(encoding="utf-8").rstrip("\n") + footer
            label = f"{page['scope']:7s} {stored_path(page)}"
            current, page_id = read_back(mcp, page)
            # the footer carries a date and commit, so compare the content above it
            same = current is not None and current.split("\n\nRecorded ")[0].rstrip() == \
                body.split("\n\nRecorded ")[0].rstrip()
            if same:
                print(f"ok      {label}: already current")
                continue
            action = "create" if current is None else "update"
            if not apply:
                print(f"would   {label}: {action} ({len(body)} chars)")
                continue
            args = {"scope": page["scope"], "path": page["path"], "body": body,
                    "kind": page["kind"], "tier": page["tier"], "pinned": page["pinned"],
                    "tags": page["tags"], "abstract": page["abstract"]}
            if current is None:
                args["create_only"] = True
            else:
                args["expected_page_id"] = page_id
            ok, payload = mcp.tool("memory_write_page", args)
            if not ok and page["scope"] == "profile" and "profile is off" in str(payload):
                # A multi-user server keeps the cross-project profile off by default.
                # That is the server owner's setting, so it is not changed from here:
                # the page goes to the global scope under the same stored path, where
                # it is readable but contributes no line to the session-start digest.
                print(f"note    {label}: the profile is off on this server; storing it as a "
                      f"global page instead (no session-start digest line)")
                args.update({"scope": "global", "path": stored_path(page)})
                ok, payload = mcp.tool("memory_write_page", args)
            if not ok:
                print(f"FAIL    {label}: {payload}")
                failures += 1
                continue
            warn = payload.get("digest_warning") if isinstance(payload, dict) else None
            stored, _ = read_back(mcp, page)
            if stored is None or stored.rstrip() != body.rstrip():
                print(f"FAIL    {label}: read-back differs from the file")
                failures += 1
                continue
            print(f"wrote   {label}: {action}, read back identical ({len(body)} chars)"
                  + (f" | digest warning: {warn}" if warn else ""))
    finally:
        mcp.close()
    if not apply:
        print("\ndry run: nothing was written. Re-run with --apply to publish.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
