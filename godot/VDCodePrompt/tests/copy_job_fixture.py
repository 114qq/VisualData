"""Validate the staged PNG and emulate receipts. Never launch the clipboard script."""
import base64
import hashlib
from pathlib import Path
import re
import sys
import time

scenario, expected, *flags = sys.argv[1:]
if flags[:-1] != ["-NoLogo", "-NoProfile", "-NonInteractive", "-STA", "-EncodedCommand"]:
    raise SystemExit(2)
# Treat the fixed helper argument strictly as data.
text = base64.b64decode(flags[-1], validate=True).decode("utf-16-le")
match = re.search(r"FromBase64String\('([A-Za-z0-9+/=]+)'\)", text)
if not match:
    raise SystemExit(3)
path = Path(base64.b64decode(match.group(1), validate=True).decode("utf-8"))
if path.name != "card.png" or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
    raise SystemExit(4)
if scenario == "slow":
    time.sleep(1.2)
elif scenario == "held":
    (path.parent / "ready").write_text("waiting")
    time.sleep(30)
elif scenario == "wrong":
    print('{"status":"verified"}')
    raise SystemExit(0)
elif scenario == "error":
    print('{"status":"copied"}', file=sys.stderr)
    raise SystemExit(1)
elif scenario == "quiet":
    raise SystemExit(0)
elif scenario == "overflow":
    print("x" * 20000)
    raise SystemExit(0)
elif scenario != "ok":
    raise SystemExit(5)
print('{"status":"copied"}')
