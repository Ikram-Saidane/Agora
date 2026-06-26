"""
Agora — Agent 2 : Retrieval
Cherche les chunks les plus pertinents dans Qdrant
"""

from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

from agents import query

load_dotenv()

COLLECTION_NAME  = "agora_corpus"
EMBEDDING_MODEL  = "BAAI/bge-m3"
TOP_K = 5

_model  = None
_client = None

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model

def get_client():
    global _client
    if _client is None:
        _client = QdrantClient(path="data/qdrant_storage")
    return _client


def retrieve(query: str, top_k: int = TOP_K) -> list[dict]:
    """Cherche les chunks les plus proches sémantiquement de la query."""
    
    query_vector = get_model().encode(query, normalize_embeddings=True).tolist()

    results = get_client().query_points(
    collection_name=COLLECTION_NAME,
    query=query_vector,
    limit=top_k,
    with_payload=True,
    ).points

    chunks = []
    for r in results:
        chunks.append({
            "score":    round(r.score, 4),
            "source":   r.payload["source"],
            "page":     r.payload["page"],
            "text":     r.payload["text"],
        })

    return chunks


if __name__ == "__main__":
    query = "Quelles sont les obligations légales imposées par l'AI Act aux développeurs ?"
    results = retrieve(query)

    print(f"\nTop {TOP_K} chunks pertinents :\n")
    for i, r in enumerate(results, 1):
        print(f"[{i}] Source : {r['source']} — Page {r['page']} — Score : {r['score']}")
        print(f"     {r['text'][:200]}...")
        print()