import pathlib, sys
t = pathlib.Path("app/core/license.py").read_text(encoding="utf-8")
if "REPLACE_WITH_YOUR_PUBLIC_KEY" in t: sys.exit("Run vendor/keygen.py first, then commit app/core/license.py")
print("License lock found in the app. OK")
