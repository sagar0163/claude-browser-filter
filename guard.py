#!/usr/bin/env python3
"""PreToolUse hook: stop Claude's Browser pane from opening blocklisted sites."""
import json
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

LIST = Path(__file__).with_name("blocklist.txt")


def load():
    lines = (l.split("#")[0].strip().lower().rstrip(".") for l in LIST.read_text().splitlines())
    return {l for l in lines if l}


def host_of(url):
    url = "".join(c for c in url if c not in "\t\r\n").strip().replace("\\", "/")
    if url.lower() in ("back", "forward", ""):
        return ""
    scheme, sep, rest = url.partition(":")
    if sep and scheme.lower() in ("http", "https", "ws", "wss"):
        url = "https://" + rest.lstrip("/")
    elif "://" not in url:
        url = "https://" + url.lstrip("/")
    host = urlsplit(url).hostname or ""
    host = unquote(host).replace("。", ".")
    return host.encode("idna").decode().lower().rstrip(".")


def urls(tool, args):
    if tool.endswith("browser_batch"):
        for a in args.get("actions") or []:
            yield from urls(a.get("name", ""), a.get("input") or {})
    elif tool.endswith(("navigate", "preview_start")) and args.get("url"):
        yield args["url"]


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason}}))


def main():
    try:
        data = json.load(sys.stdin)
        blocked = load()
        for url in urls(data.get("tool_name", ""), data.get("tool_input") or {}):
            parts = host_of(url).split(".")
            for i in range(len(parts)):
                domain = ".".join(parts[i:])
                if domain in blocked:
                    return deny(f"Blocked by claude-browser-filter: {domain} is in {LIST}")
    except Exception as e:
        deny(f"claude-browser-filter could not check this call: {e!r}")


if __name__ == "__main__":
    main()
