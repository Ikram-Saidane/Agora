"""
Agora — Découpage sémantique des pages en chunks
Découpe le texte en morceaux de ~512 tokens avec overlap
"""

import json
from pathlib import Path


def split_into_chunks(text: str, chunk_size: int = 512, overlap: int = 50) -> list[str]:
    """Découpe un texte en chunks de chunk_size mots avec overlap."""
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        if len(chunk.strip()) > 30:  # ignore les chunks trop courts
            chunks.append(chunk)
        start += chunk_size - overlap

    return chunks


def chunk_pages(pages: list[dict], chunk_size: int = 512, overlap: int = 50) -> list[dict]:
    """Découpe toutes les pages en chunks avec métadonnées."""
    all_chunks = []
    chunk_id = 0

    for page in pages:
        text_chunks = split_into_chunks(page["text"], chunk_size, overlap)

        for i, chunk_text in enumerate(text_chunks):
            all_chunks.append({
                "id":       chunk_id,
                "source":   page["source"],
                "filename": page["filename"],
                "page":     page["page"],
                "chunk":    i,
                "text":     chunk_text,
            })
            chunk_id += 1

    return all_chunks


def chunk_all(input_path: str = "data/processed/all_pages.json",
              output_path: str = "data/processed/all_chunks.json"):

    print("\n" + "=" * 56)
    print("  AGORA — Chunking sémantique")
    print("=" * 56)

    # Charge les pages
    with open(input_path, "r", encoding="utf-8") as f:
        pages = json.load(f)
    print(f"\n  Pages chargées : {len(pages)}")

    # Découpe en chunks
    chunks = chunk_pages(pages)
    print(f"  Chunks générés : {len(chunks)}")

    # Stats par document
    sources = {}
    for c in chunks:
        sources[c["source"]] = sources.get(c["source"], 0) + 1
    print("\n  Répartition par document :")
    for source, count in sources.items():
        print(f"    {source:10s} — {count} chunks")

    # Sauvegarde
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)

    print(f"\n  [save] {out}")
    print("=" * 56 + "\n")

    return chunks


if __name__ == "__main__":
    chunk_all()