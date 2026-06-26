"""
Agora — Graph LangGraph
Orchestre les 4 agents dans un pipeline structuré
"""

from typing import TypedDict
from langgraph.graph import StateGraph, END
from query import decompose_query
from retrieval import retrieve
from analysis import analyze
from citation import validate_citations


# État partagé entre tous les agents
class AgoraState(TypedDict):
    question:    str
    reformulated: str
    chunks:      list[dict]
    answer:      str
    final:       str


# ── Noeuds du graph ──────────────────────────────────

def node_query(state: AgoraState) -> AgoraState:
    print("\n[ Agent 1 ] Reformulation de la question...")
    result = decompose_query(state["question"])
    print(f"  → {result['reformulated'][:80]}...")
    return {**state, "reformulated": result["reformulated"]}


def node_retrieval(state: AgoraState) -> AgoraState:
    print("\n[ Agent 2 ] Recherche dans le corpus...")
    chunks = retrieve(state["reformulated"])
    print(f"  → {len(chunks)} chunks récupérés")
    for c in chunks:
        print(f"     {c['source']} — Page {c['page']} — Score {c['score']}")
    return {**state, "chunks": chunks}


def node_analysis(state: AgoraState) -> AgoraState:
    print("\n[ Agent 3 ] Analyse juridique...")
    answer = analyze(state["question"], state["chunks"])
    print(f"  → Réponse générée ({len(answer)} caractères)")
    return {**state, "answer": answer}


def node_citation(state: AgoraState) -> AgoraState:
    print("\n[ Agent 4 ] Validation des citations...")
    final = validate_citations(state["answer"], state["chunks"])
    print(f"  → Citations validées")
    return {**state, "final": final}


# ── Construction du graph ────────────────────────────

def build_graph():
    graph = StateGraph(AgoraState)

    graph.add_node("query",    node_query)
    graph.add_node("retrieval", node_retrieval)
    graph.add_node("analysis", node_analysis)
    graph.add_node("citation", node_citation)

    graph.set_entry_point("query")
    graph.add_edge("query",    "retrieval")
    graph.add_edge("retrieval", "analysis")
    graph.add_edge("analysis", "citation")
    graph.add_edge("citation", END)

    return graph.compile()


def run(question: str) -> str:
    """Lance le pipeline complet et retourne la réponse finale."""
    app = build_graph()

    print("\n" + "="*56)
    print(f"  AGORA — Question : {question}")
    print("="*56)

    result = app.invoke({"question": question})

    print("\n" + "="*56)
    print("  RÉPONSE FINALE")
    print("="*56)
    print(result["final"])
    print("="*56 + "\n")

    return result["final"]


if __name__ == "__main__":
    run("Mon appli IA doit-elle respecter l'AI Act ?")