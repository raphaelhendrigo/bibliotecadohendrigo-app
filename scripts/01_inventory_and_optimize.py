"""
Etapa 1 + 2 — Inventário seguro e otimização das imagens.

- Lê (somente leitura) as fotos originais das capas.
- Calcula hash SHA-256, dimensões, orientação EXIF, tamanho, datas.
- Corrige orientação por EXIF, gera WebP grande (max 1400px) e thumbnail (max 480px).
- REMOVE metadados EXIF das versões publicadas.
- NUNCA altera ou apaga os arquivos originais.

Saídas:
  data/processed/inventory.json   (uso interno, contém caminhos locais)
  data/reports/inventory.csv      (uso interno)
  public/covers/full/<stem>.webp
  public/covers/thumb/<stem>.webp
"""
from __future__ import annotations
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = Path(r"C:\Users\rapha\OneDrive - tcm.sp.gov.br\apps\biblioteca pessoal\fotos capas dos livros")
FULL_DIR = ROOT / "public" / "covers" / "full"
THUMB_DIR = ROOT / "public" / "covers" / "thumb"
PROC_DIR = ROOT / "data" / "processed"
REPORTS_DIR = ROOT / "data" / "reports"

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
FULL_MAX = 1400
THUMB_MAX = 480
FULL_Q = 82
THUMB_Q = 80
FORCE = "--force" in sys.argv

for d in (FULL_DIR, THUMB_DIR, PROC_DIR, REPORTS_DIR):
    d.mkdir(parents=True, exist_ok=True)


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).astimezone().isoformat()


def make_webp(img: Image.Image, dest: Path, max_side: int, quality: int) -> tuple[int, int]:
    work = img.copy()
    work.thumbnail((max_side, max_side), Image.LANCZOS)
    if work.mode in ("RGBA", "P"):
        work = work.convert("RGB")
    # Sem parâmetro exif => metadados removidos das versões publicadas.
    work.save(dest, "WEBP", quality=quality, method=6)
    return work.size


def main() -> None:
    if not SRC_DIR.exists():
        print(f"ERRO: pasta de fotos nao encontrada: {SRC_DIR}", file=sys.stderr)
        sys.exit(1)

    files = sorted(p for p in SRC_DIR.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED)
    print(f"Encontrados {len(files)} arquivos suportados em:\n  {SRC_DIR}")

    inventory = []
    errors = 0
    for i, path in enumerate(files, 1):
        stem = path.stem
        rec = {
            "stem": stem,
            "original_filename": path.name,
            "original_path": str(path),
            "extension": path.suffix.lower(),
            "bytes": path.stat().st_size,
            "modified": iso(path.stat().st_mtime),
            "created": iso(path.stat().st_ctime),
            "sha256": None,
            "width": None,
            "height": None,
            "exif_orientation": None,
            "cover_full": f"covers/full/{stem}.webp",
            "cover_thumb": f"covers/thumb/{stem}.webp",
            "status": "ok",
            "error": None,
        }
        try:
            rec["sha256"] = sha256_of(path)
            with Image.open(path) as img:
                exif = None
                try:
                    exif = img.getexif()
                    rec["exif_orientation"] = exif.get(274) if exif else None
                except Exception:
                    pass
                # Corrige orientacao conforme EXIF e descarta o tag.
                img = ImageOps.exif_transpose(img)
                rec["width"], rec["height"] = img.size

                full_dest = FULL_DIR / f"{stem}.webp"
                thumb_dest = THUMB_DIR / f"{stem}.webp"
                if FORCE or not full_dest.exists():
                    make_webp(img, full_dest, FULL_MAX, FULL_Q)
                if FORCE or not thumb_dest.exists():
                    make_webp(img, thumb_dest, THUMB_MAX, THUMB_Q)
        except (UnidentifiedImageError, OSError) as e:
            rec["status"] = "error"
            rec["error"] = f"{type(e).__name__}: {e}"
            errors += 1
            print(f"  [ERRO] {path.name}: {e}", file=sys.stderr)
        inventory.append(rec)
        if i % 25 == 0 or i == len(files):
            print(f"  processados {i}/{len(files)}")

    (PROC_DIR / "inventory.json").write_text(
        json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    # CSV de backup (uso interno)
    cols = ["stem", "original_filename", "extension", "bytes", "modified",
            "sha256", "width", "height", "exif_orientation", "status", "error"]
    with (REPORTS_DIR / "inventory.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(inventory)

    ok = sum(1 for r in inventory if r["status"] == "ok")
    print(f"\nInventario concluido: {ok} OK, {errors} erros, total {len(inventory)}.")
    print(f"  -> {PROC_DIR / 'inventory.json'}")
    print(f"  -> {REPORTS_DIR / 'inventory.csv'}")
    print(f"  -> WebP em {FULL_DIR} e {THUMB_DIR}")


if __name__ == "__main__":
    main()
