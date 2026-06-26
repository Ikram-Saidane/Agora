"""
Agora — Téléchargeur des corpus réglementaires EU
Télécharge AI Act, RGPD, DSA, DMA depuis EUR-Lex (domaine public)
"""

import requests
import time
from pathlib import Path

DOCUMENTS = {
    "ai_act_fr": {
        "url": "https://eur-lex.europa.eu/legal-content/FR/TXT/PDF/?uri=OJ:L_202401689",
        "filename": "ai_act_fr.pdf",
        "description": "Règlement IA (AI Act) 2024/1689",
        "pages_attendues": "~150 pages",
    },
    "rgpd_fr": {
        "url": "https://eur-lex.europa.eu/legal-content/FR/TXT/PDF/?uri=CELEX:32016R0679",
        "filename": "rgpd_fr.pdf",
        "description": "Règlement Général sur la Protection des Données",
        "pages_attendues": "~88 pages",
    },
    "dsa_fr": {
        "url": "https://eur-lex.europa.eu/legal-content/FR/TXT/PDF/?uri=CELEX:32022R2065",
        "filename": "dsa_fr.pdf",
        "description": "Digital Services Act 2022/2065",
        "pages_attendues": "~92 pages",
    },
    "dma_fr": {
        "url": "https://eur-lex.europa.eu/legal-content/FR/TXT/PDF/?uri=CELEX:32022R1925",
        "filename": "dma_fr.pdf",
        "description": "Digital Markets Act 2022/1925",
        "pages_attendues": "~68 pages",
    },
}


def download_file(url: str, filepath: Path) -> bool:
    headers = {"User-Agent": "Mozilla/5.0 (academic research project)"}
    try:
        response = requests.get(url, headers=headers, timeout=90, stream=True)
        response.raise_for_status()

        total = int(response.headers.get("content-length", 0))
        downloaded = 0

        with open(filepath, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
                downloaded += len(chunk)
                if total:
                    pct = downloaded / total * 100
                    print(f"\r  Progression : {pct:.0f}%", end="", flush=True)
        print()
        return True

    except requests.RequestException as e:
        print(f"\n  [erreur] {e}")
        if filepath.exists():
            filepath.unlink()
        return False


def verify_pdf(filepath: Path) -> dict:
    try:
        import fitz
        doc = fitz.open(str(filepath))
        pages = len(doc)
        doc.close()
        return {"ok": True, "pages": pages}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def download_all(output_dir: str = "data/raw", force: bool = False) -> dict:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    print("\n" + "=" * 56)
    print("  AGORA — Téléchargement du corpus réglementaire EU")
    print("=" * 56)

    results = {}

    for key, doc in DOCUMENTS.items():
        filepath = out / doc["filename"]
        print(f"\n[{key}]  {doc['description']}  ({doc['pages_attendues']})")

        if filepath.exists() and not force:
            size_mb = filepath.stat().st_size / 1_000_000
            print(f"  [skip] Déjà présent — {size_mb:.1f} MB")
            results[key] = "skipped"
            continue

        success = download_file(doc["url"], filepath)

        if success:
            info = verify_pdf(filepath)
            size_mb = filepath.stat().st_size / 1_000_000
            if info["ok"]:
                print(f"  [ok]  {info['pages']} pages — {size_mb:.1f} MB")
                results[key] = "downloaded"
            else:
                print(f"  [warning] PDF non lisible : {info.get('error')}")
                results[key] = "warning"
        else:
            results[key] = "failed"

        time.sleep(1.5)

    # Résumé
    print("\n" + "=" * 56)
    print("  Résumé")
    print("=" * 56)
    icons = {"downloaded": "✓", "skipped": "–", "warning": "⚠", "failed": "✗"}
    for key, status in results.items():
        fname = DOCUMENTS[key]["filename"]
        print(f"  {icons[status]}  {fname:35s} {status}")

    existing = [
        out / d["filename"]
        for d in DOCUMENTS.values()
        if (out / d["filename"]).exists()
    ]
    total_mb = sum(f.stat().st_size for f in existing) / 1_000_000
    print(f"\n  Total : {total_mb:.1f} MB — {len(existing)}/{len(DOCUMENTS)} fichiers")
    print("=" * 56 + "\n")

    return results


if __name__ == "__main__":
    download_all()