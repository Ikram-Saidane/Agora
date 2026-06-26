"""
Agora — Évaluation RAGAS
Mesure la qualité du système RAG : faithfulness, relevance, recall
"""

import json
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'agents')))
from datasets import Dataset
from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_recall,
    context_precision,
)
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from langchain_groq import ChatGroq
from langchain_community.embeddings import HuggingFaceEmbeddings
from query import decompose_query
from retrieval import retrieve
from analysis import analyze

# ── Dataset de test ──────────────────────────────────
# 10 questions avec réponses de référence
TEST_QUESTIONS = [
    {
        "question": "Qu'est-ce qu'un système d'IA à haut risque selon l'AI Act ?",
        "ground_truth": "Un système d'IA à haut risque est un système présentant des risques significatifs pour la santé, la sécurité ou les droits fondamentaux des personnes, utilisé dans des domaines critiques comme la santé, l'éducation, l'emploi ou les infrastructures."
    },
    {
        "question": "Quelles sont les obligations du responsable du traitement selon le RGPD ?",
        "ground_truth": "Le responsable du traitement doit respecter les principes de protection des données, tenir un registre des activités, assurer la sécurité des données, notifier les violations et coopérer avec les autorités de contrôle."
    },
    {
        "question": "Qu'est-ce que le droit à l'effacement selon le RGPD ?",
        "ground_truth": "Le droit à l'effacement permet à une personne de demander la suppression de ses données personnelles lorsqu'elles ne sont plus nécessaires, lorsque le consentement est retiré ou lorsque le traitement est illicite."
    },
    {
        "question": "Quelles sont les sanctions prévues par l'AI Act ?",
        "ground_truth": "L'AI Act prévoit des amendes pouvant atteindre 35 millions d'euros ou 7% du chiffre d'affaires mondial annuel pour les violations les plus graves concernant les pratiques d'IA interdites."
    },
    {
        "question": "Qu'est-ce que la transparence dans l'AI Act ?",
        "ground_truth": "La transparence dans l'AI Act impose aux fournisseurs de systèmes d'IA d'informer les utilisateurs qu'ils interagissent avec un système d'IA, notamment pour les chatbots et les systèmes de manipulation émotionnelle."
    },
    {
        "question": "Quelles sont les obligations des plateformes selon le DSA ?",
        "ground_truth": "Le DSA impose aux plateformes en ligne de supprimer les contenus illicites, de fournir de la transparence sur les algorithmes de recommandation, de protéger les mineurs et de coopérer avec les autorités."
    },
    {
        "question": "Qu'est-ce qu'un contrôleur d'accès selon le DMA ?",
        "ground_truth": "Un contrôleur d'accès est une grande plateforme numérique qui fournit des services de plateforme essentiels et qui atteint des seuils définis en termes de chiffre d'affaires, capitalisation boursière et nombre d'utilisateurs actifs."
    },
    {
        "question": "Quelles données sont considérées comme sensibles selon le RGPD ?",
        "ground_truth": "Les données sensibles incluent les données révélant l'origine raciale, les opinions politiques, les convictions religieuses, les données génétiques, biométriques, de santé, et concernant la vie ou l'orientation sexuelle."
    },
    {
        "question": "Qu'est-ce que l'évaluation de la conformité dans l'AI Act ?",
        "ground_truth": "L'évaluation de la conformité est la procédure permettant de démontrer qu'un système d'IA à haut risque respecte les exigences du règlement, réalisée avant la mise sur le marché."
    },
    {
        "question": "Quels sont les droits des utilisateurs selon le DSA ?",
        "ground_truth": "Le DSA garantit aux utilisateurs le droit de contester les décisions de modération, d'accéder à des recours effectifs, d'être informés sur les contenus supprimés et de ne pas faire l'objet de publicité ciblée basée sur des données sensibles."
    },
]


def run_evaluation():
    print("\n" + "=" * 56)
    print("  AGORA — Évaluation RAGAS")
    print("=" * 56)
    print(f"\n  Questions de test : {len(TEST_QUESTIONS)}")
    print("  Métriques : faithfulness · relevancy · precision · recall\n")

    questions    = []
    answers      = []
    contexts     = []
    ground_truths = []

    for i, item in enumerate(TEST_QUESTIONS, 1):
        print(f"  [{i:02d}/{len(TEST_QUESTIONS)}] {item['question'][:60]}...")
        try:
            # Pipeline complet
            reformed = decompose_query(item["question"])["reformulated"]
            chunks   = retrieve(reformed)
            answer   = analyze(item["question"], chunks)

            questions.append(item["question"])
            answers.append(answer)
            contexts.append([c["text"] for c in chunks])
            ground_truths.append(item["ground_truth"])

        except Exception as e:
            import traceback
            print(f"         [erreur] {e}")
            traceback.print_exc()
            

    # Dataset RAGAS
    dataset = Dataset.from_dict({
        "question":   questions,
        "answer":     answers,
        "contexts":   contexts,
        "ground_truth": ground_truths,
    })

    print("\n  Calcul des métriques RAGAS...")
    groq_llm = LangchainLLMWrapper(ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY")
    ))  

    embeddings = LangchainEmbeddingsWrapper(HuggingFaceEmbeddings(
        model_name="BAAI/bge-m3"
    ))

    results = evaluate(
        dataset,
        metrics=[
            faithfulness,
            answer_relevancy,
            context_precision,
            context_recall,
    ],
    llm=groq_llm,
    embeddings=embeddings,
    )
  
    # Affichage des résultats
    print("\n" + "=" * 56)
    print("  Résultats RAGAS")
    print("=" * 56)
    import numpy as np
    faith   = float(np.mean(results['faithfulness']))
    relev   = float(np.mean(results['answer_relevancy']))
    prec    = float(np.mean(results['context_precision']))
    recall  = float(np.mean(results['context_recall']))

    print(f"  Faithfulness      : {faith:.4f}")
    print(f"  Answer Relevancy  : {relev:.4f}")
    print(f"  Context Precision : {prec:.4f}")
    print(f"  Context Recall    : {recall:.4f}")

    print("=" * 56)

    # Sauvegarde
    output ={
                "metrics": {
                    "faithfulness":      round(faith,  4),
                    "answer_relevancy":  round(relev,  4),
                    "context_precision": round(prec,   4),
                    "context_recall":    round(recall, 4),
                },
    }
    with open("evaluation/ragas_results.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print("\n  [save] evaluation/ragas_results.json")
    print("=" * 56 + "\n")

    return results


if __name__ == "__main__":
    run_evaluation()