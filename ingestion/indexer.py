"""
Agora — Indexation des chunks dans Qdrant
Génère les embeddings avec BAAI/bge-m3 et les stocke dans Qdrant
"""

import json
from pathlib import Path
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer

COLLECTION_NAME = "agora_corpus"
EMBEDDING_MODEL  = "BAAI/bge-m3"
VECTOR_SIZE      = 1024  # dimension de bge-m3


def load_chunks(path: str = "data/processed/all_chunks.json") -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def create_collection(client: QdrantClient):
    """Crée la collection Qdrant si elle n'existe pas."""
    existing = [c.name for c in client.get_collections().collections]
    if COLLECTION_NAME in existing:
        print(f"  [skip] Collection '{COLLECTION_NAME}' déjà existante")
        return
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
    )
    print(f"  [ok] Collection '{COLLECTION_NAME}' créée")


def index_chunks(
    chunks_path: str = "data/processed/all_chunks.json",
    batch_size: int = 32,
):
    print("\n" + "=" * 56)
    print("  AGORA — Indexation dans Qdrant")
    print("=" * 56)

    # Chargement des chunks
    chunks = load_chunks(chunks_path)
    print(f"\n  Chunks à indexer : {len(chunks)}")

    # Connexion Qdrant
    client = QdrantClient(path="data/qdrant_storage")
    create_collection(client)

    # Chargement du modèle d'embeddings
    print(f"\n  Chargement du modèle {EMBEDDING_MODEL}...")
    model = SentenceTransformer(EMBEDDING_MODEL)
    print(f"  [ok] Modèle chargé")

    # Indexation par batch
    print(f"\n  Indexation par batches de {batch_size}...")
    texts = [c["text"] for c in chunks]
    total = 0

    for i in range(0, len(chunks), batch_size):
        batch_chunks = chunks[i: i + batch_size]
        batch_texts  = texts[i: i + batch_size]

        # Génération des embeddings
        embeddings = model.encode(batch_texts, normalize_embeddings=True)

        # Construction des points Qdrant
        points = [
            PointStruct(
                id=chunk["id"],
                vector=embedding.tolist(),
                payload={
                    "source":   chunk["source"],
                    "filename": chunk["filename"],
                    "page":     chunk["page"],
                    "chunk":    chunk["chunk"],
                    "text":     chunk["text"],
                },
            )
            for chunk, embedding in zip(batch_chunks, embeddings)
        ]

        client.upsert(collection_name=COLLECTION_NAME, points=points)
        total += len(points)
        print(f"\r  Indexés : {total}/{len(chunks)}", end="", flush=True)

    print(f"\n\n  [ok] {total} chunks indexés dans Qdrant")

    # Vérification finale
    info = client.get_collection(COLLECTION_NAME)
    print(f"  [ok] Collection '{COLLECTION_NAME}' — {info.points_count} points")
    print("=" * 56 + "\n")


if __name__ == "__main__":
    index_chunks()