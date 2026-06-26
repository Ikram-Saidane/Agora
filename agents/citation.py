"""
Agora — Agent 4 : Citation Validator
Vérifie et formate les sources citées dans la réponse
"""

from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """Tu es un expert en vérification juridique. 
Ta tâche est de prendre une réponse juridique et de t'assurer que 
chaque affirmation importante est bien sourcée avec une référence précise.

Format de sortie attendu :
- Garde la structure de la réponse originale
- Après chaque affirmation importante, ajoute [Source: NOM_RÈGLEMENT, Page X]
- Si une affirmation n'a pas de source claire, marque-la avec [À VÉRIFIER]
- Réponds en français uniquement"""


def validate_citations(answer: str, chunks: list[dict]) -> str:
    """Valide et enrichit les citations dans la réponse."""

    # Construit la liste des sources disponibles
    sources_info = ""
    for i, chunk in enumerate(chunks, 1):
        sources_info += f"Source {i} : {chunk['source']}, Page {chunk['page']}\n"

    prompt = f"""Voici une réponse juridique à valider :

{answer}

Sources disponibles pour vérification :
{sources_info}

Reformule la réponse en t'assurant que chaque affirmation clé 
est bien sourcée avec les références disponibles."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": prompt}
        ],
        temperature=0.1,
        max_tokens=1200,
    )

    return response.choices[0].message.content.strip()


if __name__ == "__main__":
    from retrieval import retrieve
    from query import decompose_query
    from analysis import analyze

    question = "Mon appli IA doit-elle respecter l'AI Act ?"

    print("[ Agent 1 ] Reformulation...")
    reformed = decompose_query(question)["reformulated"]

    print("[ Agent 2 ] Retrieval...")
    chunks = retrieve(reformed)

    print("[ Agent 3 ] Analyse...")
    answer = analyze(question, chunks)

    print("[ Agent 4 ] Validation des citations...")
    final = validate_citations(answer, chunks)

    print(f"\n{'='*56}")
    print(final)
    print('='*56)