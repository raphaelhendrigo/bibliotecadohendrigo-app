from __future__ import annotations
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "processed" / "inventory.json"
DEST = ROOT / "public" / "data" / "inventory.json"

if not SOURCE.exists():
    raise SystemExit(f"ERRO: arquivo de inventário não encontrado em {SOURCE}")

DEST.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(SOURCE, DEST)
print(f"Inventário copiado para {DEST}")
