"""Creates a license key for ONE computer and logs it in license_register.csv.
Examples:
  python make_license.py 4F2A9-C81D3-77B0E-12A94 --name "Cafe" --months 12     (timed key)
  python make_license.py 4F2A9-C81D3-77B0E-12A94 --name "Cafe"                 (lifetime key)
  python make_license.py 4F2A9-C81D3-77B0E-12A94 --name "Trial" --days 7       (trial key)
  python make_license.py 4F2A9-C81D3-77B0E-12A94 --name "Test" --days -1       (already expired, for testing)"""
import argparse, base64, csv, datetime, hashlib, json, re, sys
from pathlib import Path
from cryptography.hazmat.primitives.serialization import load_pem_private_key

HERE = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
KEY, REG = HERE / "vendor_private.pem", HERE / "license_register.csv"
MID = re.compile(r"^[0-9A-F]{5}(-[0-9A-F]{5}){3}$")
b64 = lambda x: base64.urlsafe_b64encode(x).decode().rstrip("=")

def sign(mid, name="", months=None, days=None):
    mid = mid.strip().upper()
    if not MID.match(mid): raise ValueError("The Machine ID looks wrong. It should look like 4F2A9-C81D3-77B0E-12A94")
    if not KEY.exists(): raise FileNotFoundError("vendor_private.pem is not next to this file. Run keygen.py once, or copy your existing key here.")
    today = datetime.date.today()
    span = days if days is not None else (int(months * 30.44) if months else None)
    exp = (today + datetime.timedelta(days=span)).isoformat() if span is not None else None
    kind = "trial" if days is not None else ("timed" if months else "lifetime")
    payload = json.dumps({"mid": mid, "name": name.strip(), "iat": today.isoformat(), "exp": exp}, separators=(",", ":")).encode()
    lic = b64(payload) + "." + b64(load_pem_private_key(KEY.read_bytes(), None).sign(payload))
    new = not REG.exists()
    with REG.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new: w.writerow(["issued", "cafe", "machine_id", "type", "expires", "key_fingerprint"])
        w.writerow([today.isoformat(), name.strip(), mid, kind, exp or "never", hashlib.sha256(lic.encode()).hexdigest()[:12]])
    return lic, exp

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("mid"); a.add_argument("--name", default=""); a.add_argument("--months", type=float); a.add_argument("--days", type=int); a = a.parse_args()
    try: lic, exp = sign(a.mid, a.name, a.months, a.days)
    except (ValueError, FileNotFoundError) as e: raise SystemExit(f"Error: {e}")
    print(f"\nKey for {a.name or 'customer'} - {'expires ' + exp if exp else 'never expires'}. Send this whole key:\n\n{lic}\n")
