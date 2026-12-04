"""Run ONCE. Makes your master key (vendor_private.pem) and puts the matching lock inside the app automatically."""
import base64, re
from pathlib import Path
from cryptography.hazmat.primitives import serialization as s
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

HERE = Path(__file__).resolve().parent
pem, lic = HERE / "vendor_private.pem", HERE.parent / "app" / "core" / "license.py"
if pem.exists(): raise SystemExit("vendor_private.pem already exists. Not overwriting it. (Delete it only if you want to start over.)")
if not lic.exists(): raise SystemExit(f"Cannot find {lic}. Run this from the Lobby-Production/vendor folder.")
k = Ed25519PrivateKey.generate()
pub = base64.b64encode(k.public_key().public_bytes(s.Encoding.Raw, s.PublicFormat.Raw)).decode()
new, n = re.subn(r'PUBLIC_KEY_B64 = "[^"]*"', lambda m: f'PUBLIC_KEY_B64 = "{pub}"', lic.read_text(encoding="utf-8"), count=1)
if n != 1: raise SystemExit("Could not find PUBLIC_KEY_B64 in app/core/license.py")
pem.write_bytes(k.private_bytes(s.Encoding.PEM, s.PrivateFormat.PKCS8, s.NoEncryption()))
lic.write_text(new, encoding="utf-8")
print("\nDONE.\n1. Your MASTER KEY was saved as vendor/vendor_private.pem. Download it and keep it safe. Never share it.\n2. The matching lock was placed inside the app for you. Nothing else to copy.\n")
