"""
Agora — API FastAPI
Expose le pipeline multi-agents via une API REST
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sys
import os

# Ajoute le dossier agents au path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'agents'))

from query import decompose_query
from retrieval import retrieve
from analysis import analyze
from citation import validate_citations

app = FastAPI(
    title="Agora API",
    description="Système d'intelligence réglementaire EU — AI Act, RGPD, DSA, DMA",
    version="1.0.0"
)


# ── Modèles de requête/réponse ───────────────────────

class QuestionRequest(BaseModel):
    question: str


class ChunkInfo(BaseModel):
    source: str
    page:   int
    score:  float
    text:   str


class AgoraResponse(BaseModel):
    question:     str
    reformulated: str
    chunks:       list[ChunkInfo]
    answer:       str


# ── Endpoints ────────────────────────────────────────

@app.get("/")
def root():
    return {
        "name":    "Agora API",
        "version": "1.0.0",
        "status":  "running",
        "docs":    "/docs"
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AgoraResponse)
def ask(request: QuestionRequest):
    """
    Pipeline complet : reformulation → retrieval → analyse → citations
    """
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="La question ne peut pas être vide")

    try:
        # Agent 1 — Reformulation
        result       = decompose_query(request.question)
        reformulated = result["reformulated"]

        # Agent 2 — Retrieval
        chunks = retrieve(reformulated)

        # Agent 3 — Analyse
        answer = analyze(request.question, chunks)

        # Agent 4 — Citations
        final = validate_citations(answer, chunks)

        return AgoraResponse(
            question=request.question,
            reformulated=reformulated,
            chunks=[ChunkInfo(**c) for c in chunks],
            answer=final,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/corpus/stats")
def corpus_stats():
    """Statistiques sur le corpus indexé."""
    from qdrant_client import QdrantClient
    client = QdrantClient(path="data/qdrant_storage")
    info   = client.get_collection("agora_corpus")
    return {
        "collection":  "agora_corpus",
        "total_chunks": info.points_count,
        "documents":   ["AI Act", "RGPD", "DSA", "DMA"],
    }