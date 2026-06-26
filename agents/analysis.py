"""
Agora — Agent 3 : Compliance Analysis
Génère une réponse structurée basée sur les chunks récupérés
"""

from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """Tu es un expert juridique spécialisé dans les réglementations européennes 
(AI Act, RGPD, DSA, DMA). Tu analyses des extraits de textes juridiques officiels et tu 
fournis des réponses claires, précises et structurées.

Règles importantes :
- Base-toi UNIQUEMENT sur les extraits fournis
- Cite toujours la source (ex: AI Act, Page 23)
- Si l'information n'est pas dans les extraits, dis-le clairement
- Réponds en français
- Structure ta réponse avec des points clairs"""


def analyze(question: str, chunks: list[dict]) -> str:
    """Génère une réponse structurée basée sur les chunks récupérés."""

    # Construction du contexte à partir des chunks
    context = ""
    for i, chunk in enumerate(chunks, 1):
        context += f"\n[Extrait {i} — {chunk['source']}, Page {chunk['page']}]\n"
        context += chunk["text"] + "\n"

    prompt = f"""Question : {question}

Extraits juridiques pertinents :
{context}

Fournis une analyse claire et structurée en te basant uniquement sur ces extraits."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": prompt}
        ],
        temperature=0.1,
        max_tokens=1000,
    )

    return response.choices[0].message.content.strip()


if __name__ == "__main__":
    # Test avec des chunks simulés
    from retrieval import retrieve
    from query import decompose_query

    question = "Mon appli IA doit-elle respecter l'AI Act ?"

    print("[ Agent 1 ] Reformulation de la question...")
    result   = decompose_query(question)
    reformed = result["reformulated"]
    print(f"  → {reformed}\n")

    print("[ Agent 2 ] Recherche des chunks pertinents...")
    chunks = retrieve(reformed)
    print(f"  → {len(chunks)} chunks récupérés\n")

    print("[ Agent 3 ] Analyse et génération de la réponse...")
    answer = analyze(question, chunks)
    print(f"\n{'='*56}")
    print(answer)
    print('='*56)