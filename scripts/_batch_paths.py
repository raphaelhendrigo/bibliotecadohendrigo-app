"""Imprime os caminhos absolutos das capas WebP de um lote (batch) para extracao visual.
Uso: python scripts/_batch_paths.py <batch_number> [batch_size=15]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
inv = json.loads((ROOT / "data" / "processed" / "inventory.json").read_text(encoding="utf-8"))
stems = [r["stem"] for r in inv if r["status"] == "ok"]

batch = int(sys.argv[1]) if len(sys.argv) > 1 else 1
size = int(sys.argv[2]) if len(sys.argv) > 2 else 15
start = (batch - 1) * size
chunk = stems[start:start + size]
total_batches = (len(stems) + size - 1) // size

print(f"BATCH {batch}/{total_batches}  (stems {start+1}-{start+len(chunk)} de {len(stems)})")
for i, stem in enumerate(chunk, start + 1):
    print(f"{i:03d}\t{ROOT / 'public' / 'covers' / 'full' / (stem + '.webp')}")
