# claude-browser-filter

A small site filter for the Claude desktop app's Browser pane on Linux. Unofficial, not affiliated with Anthropic.

It is **not a full ad blocker**: the hook only controls which sites Claude opens.

| File | Purpose |
|---|---|
| `guard.py` | Claude Code hook that stops Claude opening sites in `blocklist.txt` |
| `blocklist.txt` | One domain per line; subdomains are blocked too |
| `hide-ads.js` | Ask Claude to run it in the pane to hide common ad slots |
| `skip-youtube-ads.js` | Ask Claude to run it on a YouTube page to skip video ads; lasts until reload. YouTube's terms discourage ad blocking |
| `dns-adguard.sh` | Optional: switch the whole computer to AdGuard DNS |
| `test_guard.py` | Tests: `python3 test_guard.py` |

## Install the hook
Add this to `~/.claude/settings.json`, replacing `/path/to` (merge with any existing `hooks`):

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "mcp__Claude_Browser__(navigate|preview_start|browser_batch)",
        "hooks": [
          {
            "type": "command",
            "command": "python3 -I \"/path/to/claude-browser-filter/guard.py\"",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

## Ad-blocking DNS (optional)
Needs systemd-resolved and NetworkManager. AdGuard receives your DNS lookups while it is on.

- On: `sudo bash dns-adguard.sh on`
- Undo: `sudo bash dns-adguard.sh off`

It changes the system DNS and the active Wi-Fi or Ethernet connection.

## Limits
- The hook does not stop ads or trackers loading inside an allowed page.
- It does not check link clicks, redirects, JavaScript navigation, or pages you open yourself.
- It does not cover Claude in Chrome or WebFetch.
- DNS blocking misses ads served from a site's own domain, such as YouTube video ads.

## Remove
Delete the `PreToolUse` entry that mentions `claude-browser-filter` from `~/.claude/settings.json`.

## License
MIT, see [LICENSE](LICENSE).
