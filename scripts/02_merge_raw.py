"""Junta os lotes data/raw/batch_*.json em data/raw/books.raw.json e relata cobertura."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
inv = json.loads((ROOT / "data" / "processed" / "inventory.json").read_text(encoding="utf-8"))
all_stems = {r["stem"] for r in inv if r["status"] == "ok"}

records = {}
for bf in sorted(RAW.glob("batch_*.json")):
    data = json.loads(bf.read_text(encoding="utf-8"))
    for rec in data:
        records[rec["stem"]] = rec

merged = [records[s] for s in sorted(records)]
(RAW / "books.raw.json").write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")

covered = set(records)
missing = sorted(all_stems - covered)
extra = sorted(covered - all_stems)
books = [r for r in merged if r.get("is_book")]
print(f"Lotes juntados: {len(merged)} registros de {len(all_stems)} imagens.")
print(f"  livros (is_book=true): {len(books)}")
print(f"  nao-livros: {len(merged) - len(books)}")
if missing:
    print(f"  FALTAM {len(missing)} imagens sem extracao:")
    for m in missing:
        print(f"    - {m}")
if extra:
    print(f"  AVISO: {len(extra)} stems desconhecidos nos lotes: {extra}")
if not missing:
    print("  -> Cobertura COMPLETA.")
print(f"  -> {RAW / 'books.raw.json'}")
