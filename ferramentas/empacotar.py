#!/usr/bin/env python3
"""Regenera o atlas dividido e empacota a skill em dist/atlas.skill.

Uso:
    python3 ferramentas/empacotar.py
"""
import subprocess
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SKILL = RAIZ / "atlas"
SAIDA = RAIZ / "dist" / "atlas.skill"


def main() -> int:
    r = subprocess.run([sys.executable, str(RAIZ / "ferramentas" / "dividir_atlas.py")])
    if r.returncode:
        return r.returncode
    SAIDA.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(SAIDA, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(SKILL.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, Path("atlas") / f.relative_to(SKILL))
    print(f"Skill empacotada em {SAIDA.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
