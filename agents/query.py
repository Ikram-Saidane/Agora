"""
Agora — Agent 1 : Query Decomposition
Reçoit la question brute, détecte la langue, reformule et décompose
"""

from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """Tu es un assistant spécialisé en droit européen (AI Act, RGPD, DSA, DMA).
Ta tâche est de reformuler la question de l'utilisateur pour la rendre plus précise 
et adaptée à une recherche dans un corpus juridique européen.

Réponds UNIQUEMENT avec la question reformulée, rien d'autre."""


def decompose_query(question: str) -> dict:
    """Reformule et améliore la question pour le retrieval."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Reformule cette question : {question}"}
        ],
        temperature=0.1,
        max_tokens=200,
    )

    reformulated = response.choices[0].message.content.strip()

    return {
        "original":     question,
        "reformulated": reformulated,
    }


if __name__ == "__main__":
    # Test rapide
    question = "Mon appli IA doit-elle respecter l'AI Act ?"
    result = decompose_query(question)
    print(f"Original     : {result['original']}")
    print(f"Reformulée   : {result['reformulated']}")