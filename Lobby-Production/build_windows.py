"""Builds LobbySetup.exe on Windows. Start it by double-clicking BUILD.bat."""
import os, re, shutil, subprocess, sys, urllib.request, venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
APP, VENDOR, OUT, ENV = ROOT / "app", ROOT / "vendor", ROOT / "output", ROOT / ".buildenv"
WIN = sys.platform == "win32"
DERIVE = ("import base64,sys;from cryptography.hazmat.primitives import serialization as s;"
          "k=s.load_pem_private_key(open(sys.argv[1],'rb').read(),None);"
          "print(base64.b64encode(k.public_key().public_bytes(s.Encoding.Raw,s.PublicFormat.Raw)).decode())")

def step(n, msg): print(f"\n=== Step {n} of 7: {msg} ===", flush=True)
def run(cmd, **kw): print(">", " ".join(str(c) for c in cmd), flush=True); subprocess.run([str(c) for c in cmd], check=True, **kw)

def main():
    step(1, "Preparing a clean build environment (first time takes a few minutes)")
    if not ENV.exists(): venv.EnvBuilder(with_pip=True).create(ENV)
    py = ENV / ("Scripts/python.exe" if WIN else "bin/python")
    run([py, "-m", "pip", "install", "--quiet", "--upgrade", "pip"])
    run([py, "-m", "pip", "install", "--quiet", "-r", APP / "requirements.txt", "pyinstaller"])

    step(2, "Your private signing key")
    pem = VENDOR / "vendor_private.pem"
    if not pem.exists():
        run([py, VENDOR / "keygen.py"]); print("\n*** A NEW signing key was created. BACK UP vendor\\vendor_private.pem NOW. ***")
    else: print("Using your existing key:", pem)
    pub = subprocess.check_output([str(py), "-c", DERIVE, str(pem)], text=True).strip()
    lic = APP / "core" / "license.py"; text = lic.read_text(encoding="utf-8")
    new, n = re.subn(r'PUBLIC_KEY_B64 = "[^"]*"', f'PUBLIC_KEY_B64 = "{pub}"', text, count=1)
    if n != 1: sys.exit("Could not find PUBLIC_KEY_B64 in app/core/license.py")
    lic.write_text(new, encoding="utf-8"); print("Public key placed inside the app (the private key never goes in).")

    step(3, "Offline files")
    htmx = APP / "core" / "static" / "js" / "htmx.min.js"
    if not htmx.exists():
        print("Downloading htmx (needs internet this one time)...")
        try: urllib.request.urlretrieve("https://unpkg.com/htmx.org@2.0.4/dist/htmx.min.js", htmx)
        except Exception as e: sys.exit(f"Could not download htmx ({e}). Connect to the internet and run BUILD.bat again.")
    print("OK:", htmx)

    step(4, "Preparing the database layout (migrations)")
    env = dict(os.environ, LOBBY_DATA=str(ROOT / ".builddata"))
    run([py, "manage.py", "makemigrations", "core"], cwd=APP, env=env)

    step(5, "Packing the program (PyInstaller, takes 3 to 10 minutes)")
    sep = os.pathsep
    add = lambda src, dst: ["--add-data", f"{APP / src}{sep}{dst}"]
    run([py, "-m", "PyInstaller", "--noconfirm", "--clean", "--name", "Lobby", "--onedir", "--console", "--collect-all", "django",
         "--collect-submodules", "core", "--collect-submodules", "config", "--hidden-import", "waitress", "--hidden-import", "openpyxl", "--hidden-import", "cryptography",
         *add("core/templates", "core/templates"), *add("core/static", "core/static"), *add("core/migrations", "core/migrations"),
         "--distpath", ROOT / "dist", "--workpath", ROOT / "build", "--specpath", ROOT / "build", APP / "run_lobby.py"], cwd=APP)

    step(6, "Building the one-file installer (Inno Setup)")
    iscc = shutil.which("iscc") or next((p for p in (r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe", r"C:\Program Files\Inno Setup 6\ISCC.exe") if Path(p).exists()), None)
    if not iscc: sys.exit("Inno Setup 6 is not installed. Install it free from jrsoftware.org/isdl.php, then run BUILD.bat again.")
    version = (ROOT / "VERSION.txt").read_text().strip() if (ROOT / "VERSION.txt").exists() else "1.0.0"
    OUT.mkdir(exist_ok=True); run([iscc, f"/DAppVersion={version}", ROOT / "installer.iss"], cwd=ROOT)

    step(7, "Finished")
    exe = OUT / "LobbySetup.exe"
    print(f"\nYOUR INSTALLER IS READY:\n  {exe}  ({exe.stat().st_size // 1024 // 1024} MB)\nGive customers ONLY this file. Next: follow Part 4 of the guide to test it.")

if __name__ == "__main__": main()
