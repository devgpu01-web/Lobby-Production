"""Run ONCE. Creates vendor_private.pem (your secret signing key) and prints the public key for the app build.
Refuses to overwrite an existing key, because replacing it would invalidate every license you have issued."""
import base64
from pathlib import Path
from cryptography.hazmat.primitives import serialization as s
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
p = Path(__file__).resolve().parent / "vendor_private.pem"
if p.exists(): raise SystemExit("vendor_private.pem already exists. Not overwriting it.")
k = Ed25519PrivateKey.generate()
p.write_bytes(k.private_bytes(s.Encoding.PEM, s.PrivateFormat.PKCS8, s.NoEncryption()))
print("Created", p, "\nBACK IT UP somewhere safe and never share it.\n\nPublic key (put in the LOBBY_PUBLIC_KEY GitHub secret):\n" + base64.b64encode(k.public_key().public_bytes(s.Encoding.Raw, s.PublicFormat.Raw)).decode())
