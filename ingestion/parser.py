"""
Agora — Parser des corpus réglementaires EU
Extrait et nettoie le texte des PDFs page par page
"""

import fitz
import json
import re
from pathlib import Path

DOCUMENTS = {
    "ai_act_fr.pdf":  "AI Act",
    "rgpd_fr.pdf":    "RGPD",
    "dsa_fr.pdf":     "DSA",
    "dma_fr.pdf":     "DMA",
}


def clean_text(text: str) -> str:
    """Nettoie le texte extrait du PDF."""
    # Supprime les sauts de ligne multiples
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Supprime les espaces multiples
    text = re.sub(r' {2,}', ' ', text)
    # Supprime les numéros de page isolés
    text = re.sub(r'^\d+\s*$', '', text, flags=re.MULTILINE)
    # Supprime les headers/footers répétitifs EU
    text = re.sub(r'FR\s+Journal officiel de l\'Union européenne.*?\n', '', text)
    text = re.sub(r'L \d+/\d+.*?\n', '', text)
    return text.strip()


def parse_pdf(pdf_path: Path, source_name: str) -> list[dict]:
    """Parse un PDF et retourne une liste de pages nettoyées."""
    doc = fitz.open(str(pdf_path))
    pages = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        raw_text = page.get_text()
        cleaned = clean_text(raw_text)

        if len(cleaned) < 50:  # ignore les pages vides ou de garde
            continue

        pages.append({
            "source":   source_name,
            "filename": pdf_path.name,
            "page":     page_num + 1,
            "text":     cleaned,
        })

    doc.close()
    print(f"  [ok] {len(pages)} pages extraites")
    return pages


def parse_all(input_dir: str = "data/raw", output_dir: str = "data/processed"):
    inp = Path(input_dir)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    print("\n" + "=" * 56)
    print("  AGORA — Parsing des corpus réglementaires")
    print("=" * 56)

    all_pages = []

    for filename, source_name in DOCUMENTS.items():
        pdf_path = inp / filename
        if not pdf_path.exists():
            print(f"\n[skip] {filename} — fichier non trouvé")
            continue

        print(f"\n[{source_name}] {filename}")
        pages = parse_pdf(pdf_path, source_name)
        all_pages.extend(pages)

        # Sauvegarde individuelle par document
        individual_path = out / f"{pdf_path.stem}_pages.json"
        with open(individual_path, "w", encoding="utf-8") as f:
            json.dump(pages, f, ensure_ascii=False, indent=2)
        print(f"  [save] {individual_path}")

    # Sauvegarde globale
    global_path = out / "all_pages.json"
    with open(global_path, "w", encoding="utf-8") as f:
        json.dump(all_pages, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 56)
    print(f"  Total : {len(all_pages)} pages extraites")
    print(f"  Fichier global : {global_path}")
    print("=" * 56 + "\n")

    return all_pages


if __name__ == "__main__":
    parse_all()