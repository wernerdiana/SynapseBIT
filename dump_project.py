from pathlib import Path

ROOT = Path(".")
OUTPUT = Path("all_code.txt")

EXTENSIONS = {".py"}

with OUTPUT.open("w", encoding="utf-8") as out:
    for path in ROOT.rglob("*"):
        if path.suffix in EXTENSIONS:
            try:
                out.write(f"\n\n===== {path} =====\n\n")
                out.write(path.read_text(encoding="utf-8", errors="ignore"))
            except Exception as e:
                out.write(f"\n[ERROR reading {path}: {e}]\n")

print("DONE -> all_code.txt created")