#!/usr/bin/env python3
"""Guard for the transcript-notes agent. Usage: guard.py pre | guard.py post

PRE  : decides allow/deny before every tool call.
POST : logs what happened after every tool call.

Rules (edit only this file to change them):
  - No terminal, git, web or MCP tools. Optional exception: the one date command.
  - Reads : .txt files inside the input folder, the config file, .md files inside
            the output folder, and directory listings inside the repo.
  - Writes: only .md files inside the output folder.
Everything is logged to .github/transcript-notes/guard.log
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote, urlparse

MODE = sys.argv[1] if len(sys.argv) > 1 else "pre"

# ---- switches --------------------------------------------------------------
ENFORCE = True               # False = log only, never block
ALLOW_DATE_COMMAND = True    # allow exactly one terminal command (for notes_<datetime>.md)
DATE_COMMAND = "Get-Date -Format yyyyMMdd_HHmmss"
SHOW_IN_CHAT = True
CURRENT_TOOL = ""
# ---------------------------------------------------------------------------

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]  # transcript-notes -> hooks -> .github -> repo root
CONFIG_PATH = ROOT / ".github" / "transcript-notes" / "config.json"
LOG_PATH = ROOT / ".github" / "transcript-notes" / "guard.log"

try:
    CFG = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
except Exception:
    CFG = {}
INPUT_DIR = (ROOT / CFG.get("input_folder", "data/transcripts")).resolve()
OUTPUT_DIR = (ROOT / CFG.get("output_folder", "docs/notes")).resolve()

BLOCKED_TOOL_RE = re.compile(
    r"terminal|shell|bash|powershell|command|exec|run|task|fetch|web|http|"
    r"browser|git|commit|push|install|mcp", re.I)
WRITE_TOOL_RE = re.compile(r"create|edit|replace|insert|write|patch|delete|rename|move", re.I)
CONTENT_KEYS = {"content", "filecontent", "contents", "newstring", "newtext", "text", "code"}
PATH_KEYS = {
    "filepath", "file_path", "path", "uri", "file", "files", "filepaths",
    "folder", "directory", "dirpath", "target", "targetfile", "destination",
}
SKIP_DIRS = {".git", ".venv", ".vscode"}


def log(msg):
    line = "%s [%s] %s" % (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), MODE, msg)
    try:
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass
    print(line, file=sys.stderr)


def respond(decision, reason=""):
    if decision == "deny" and not ENFORCE:
        log("WOULD DENY (log-only): " + reason)
        decision, reason = "allow", ""
    elif decision == "deny":
        log("DENY: " + reason)
    out = {
        "permissionDecision": decision,
        "hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision},
    }
    if reason:
        out["permissionDecisionReason"] = reason
        out["hookSpecificOutput"]["permissionDecisionReason"] = reason
    print(json.dumps(out))
    sys.exit(0)


def collect(value, key=""):
    found = []
    if isinstance(value, dict):
        for k, v in value.items():
            found += collect(v, str(k).lower())
    elif isinstance(value, list):
        for v in value:
            found += collect(v, key)
    elif isinstance(value, str) and key in PATH_KEYS:
        found.append(value)
    return found


def find_command(value):
    if isinstance(value, dict):
        for k, v in value.items():
            if str(k).lower() in ("command", "commandline", "cmd") and isinstance(v, str):
                return v
            r = find_command(v)
            if r:
                return r
    return None


def to_abs(raw):
    if raw.startswith("file://"):
        raw = unquote(urlparse(raw).path)
        if re.match(r"^/[A-Za-z]:", raw):
            raw = raw[1:]
    p = Path(raw)
    if not p.is_absolute():
        p = ROOT / p
    return p.resolve()


def inside(path, base):
    try:
        path.relative_to(base)
        return True
    except ValueError:
        return False


def check_read(p):
    if not inside(p, ROOT):
        return "outside the repository"
    parts = p.relative_to(ROOT).parts
    if parts and (parts[0].lower() in SKIP_DIRS or parts[0].lower().startswith(".env")):
        return "protected location"
    if p.is_dir() or not p.suffix:
        return None  # directory listing inside the repo is fine
    if p == CONFIG_PATH:
        return None
    if p.suffix.lower() == ".txt" and inside(p, INPUT_DIR):
        return None
    if p.suffix.lower() == ".md" and inside(p, OUTPUT_DIR):
        return None
    return "reads allowed only for .txt in %s, the config file, and .md in %s" % (
        INPUT_DIR.name, OUTPUT_DIR.name)


def check_write(p, is_dir_tool):
    if not inside(p, OUTPUT_DIR):
        return "writes allowed only inside %s" % OUTPUT_DIR.relative_to(ROOT)
    if not is_dir_tool and p.suffix.lower() != ".md":
        return "only .md files may be written"
    return None


def load_input():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return "", {}, {}
    tool = str(data.get("tool_name") or data.get("toolName") or "")
    tool_input = data.get("tool_input") or data.get("toolArgs") or {}
    if isinstance(tool_input, str):
        try:
            tool_input = json.loads(tool_input)
        except Exception:
            tool_input = {"raw": tool_input}
    return tool, tool_input, data


def run_post():
    tool, tool_input, data = load_input()
    result = data.get("tool_response") or data.get("toolResult") or data.get("tool_result") or ""
    log("tool=%s input=%s result=%s" % (tool, json.dumps(tool_input)[:200], str(result)[:150]))
    # warn if something was written outside the output folder
    for raw in collect(tool_input):
        p = to_abs(raw)
        if WRITE_TOOL_RE.search(tool) and not inside(p, OUTPUT_DIR):
            log("WARNING: write-like tool touched %s" % p)
    print(json.dumps({}))
    sys.exit(0)


def run_pre():
    tool, tool_input, _ = load_input()
    log("tool=%s input=%s" % (tool, json.dumps(tool_input)[:300]))

    # 1. terminal / git / web / MCP tools
    if BLOCKED_TOOL_RE.search(tool):
        cmd = find_command(tool_input)
        if ALLOW_DATE_COMMAND and cmd and cmd.strip() == DATE_COMMAND:
            respond("allow")
        respond("deny", "I am a transcript notes agent. The tool '%s' is not allowed." % tool)

    # 2. file tools: check paths
    keys = {str(k).lower() for k in tool_input} if isinstance(tool_input, dict) else set()
    is_write = bool(WRITE_TOOL_RE.search(tool)) or bool(keys & CONTENT_KEYS)
    paths = collect(tool_input)
    is_dir_tool = bool(re.search(r"directory|folder", tool, re.I))

    if is_write:
        if not paths:
            respond("deny", "Write blocked: no target path found in tool '%s'." % tool)
        for raw in paths:
            reason = check_write(to_abs(raw), is_dir_tool)
            if reason:
                respond("deny", "Write blocked: %s (%s)" % (reason, raw))
    else:
        for raw in paths:
            reason = check_read(to_abs(raw))
            if reason:
                respond("deny", "Read blocked: %s (%s)" % (reason, raw))

    respond("allow")


if __name__ == "__main__":
    try:
        run_post() if MODE == "post" else run_pre()
    except SystemExit:
        raise
    except Exception as exc:
        log("guard error: %s" % exc)
        if MODE == "post":
            print(json.dumps({}))
            sys.exit(0)
        respond("deny", "Guard error: %s" % exc)