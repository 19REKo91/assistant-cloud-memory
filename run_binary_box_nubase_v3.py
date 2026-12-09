# Binary Box NUBASE2020 v3 — tiny GitHub launcher
from urllib.request import urlopen
import traceback

URL = (
    "https://raw.githubusercontent.com/19REKo91/assistant-cloud-memory/"
    "main/PROJECTS/nuclear-isotope-audit/scripts/"
    "binary_box_nubase_audit_v3.py"
)

try:
    print("Downloading the audit script from GitHub...")
    with urlopen(URL, timeout=60) as response:
        code = response.read().decode("utf-8")
    print("Download complete. Starting audit...\n")
    exec(compile(code, URL, "exec"), {
        "__name__": "__main__",
        "__file__": URL
    })
except Exception:
    traceback.print_exc()
    input("\nPress Enter to close...")
