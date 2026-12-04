import os, pathlib, re, sys
k = os.environ.get("KEY", "").strip()
if not k: sys.exit("Add the LOBBY_PUBLIC_KEY repository secret first")
p = pathlib.Path("app/core/license.py"); t = p.read_text(encoding="utf-8")
n, c = re.subn(r'PUBLIC_KEY_B64 = "[^"]*"', lambda m: f'PUBLIC_KEY_B64 = "{k}"', t, count=1)
if c != 1: sys.exit("PUBLIC_KEY_B64 not found in app/core/license.py")
p.write_text(n, encoding="utf-8")
