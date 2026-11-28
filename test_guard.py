import json
import subprocess
import sys
from pathlib import Path

GUARD = str(Path(__file__).with_name("guard.py"))
NAV = "mcp__Claude_Browser__navigate"


def blocked(tool, args):
    out = subprocess.run([sys.executable, "-I", GUARD], capture_output=True, text=True,
                         input=json.dumps({"tool_name": tool, "tool_input": args}), check=True).stdout
    return '"deny"' in out


for url in ["https://doubleclick.net/", "securepubads.g.DoubleClick.net./x", "https:\\\\taboola.com",
            "https:criteo.com", "https://a@popads.net:443/", "https://%64oubleclick.net", "//outbrain.com"]:
    assert blocked(NAV, {"url": url}), url
for url in ["https://example.com", "https://notdoubleclick.net", "back",
            "https://example.com/?u=doubleclick.net", "localhost:3000"]:
    assert not blocked(NAV, {"url": url}), url
assert blocked("mcp__Claude_Browser__preview_start", {"url": "adnxs.com"})
assert not blocked("mcp__Claude_Browser__preview_start", {"name": "dev"})
assert blocked("mcp__Claude_Browser__browser_batch",
               {"actions": [{"name": "navigate", "input": {"url": "mgid.com"}}]})
print("all tests passed")
