"""
Agora — Interface Streamlit
Interface utilisateur pour le système d'intelligence réglementaire EU
"""

import streamlit as st
import requests
import sys
import os

API_URL = "http://localhost:8000"

# ── Configuration page ───────────────────────────────
st.set_page_config(
    page_title="Agora — Intelligence Réglementaire EU",
    page_icon="⚖️",
    layout="wide"
)

# ── CSS custom ───────────────────────────────────────
st.markdown("""
<style>
.main-title {
    font-size: 2.2rem;
    font-weight: 700;
    color: #003399;
    margin-bottom: 0;
}
.subtitle {
    font-size: 1rem;
    color: #666;
    margin-bottom: 2rem;
}
.chunk-card {
    background: #f8f9ff;
    border-left: 4px solid #003399;
    padding: 0.8rem 1rem;
    border-radius: 4px;
    margin-bottom: 0.8rem;
    font-size: 0.85rem;
}
.source-badge {
    background: #003399;
    color: white;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 0.75rem;
    font-weight: 600;
}
.score-badge {
    background: #e8f0fe;
    color: #003399;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 0.75rem;
}
</style>
""", unsafe_allow_html=True)

# ── Header ───────────────────────────────────────────
st.markdown('<div class="main-title">⚖️ Agora</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Système d\'intelligence réglementaire EU — '
    'AI Act · RGPD · DSA · DMA</div>',
    unsafe_allow_html=True
)

# ── Sidebar ──────────────────────────────────────────
with st.sidebar:
    st.markdown("### 📚 Corpus")
    try:
        stats = requests.get(f"{API_URL}/corpus/stats", timeout=5).json()
        st.metric("Chunks indexés", stats["total_chunks"])
        for doc in stats["documents"]:
            st.markdown(f"- {doc}")
    except:
        st.warning("API non connectée")

    st.markdown("---")
    st.markdown("### 💡 Exemples")
    exemples = [
        "Mon appli IA doit-elle respecter l'AI Act ?",
        "Quelles sont les obligations du RGPD pour une entreprise ?",
        "Qu'est-ce qu'un système d'IA à haut risque ?",
        "Quels droits ont les utilisateurs sur leurs données personnelles ?",
    ]
    for ex in exemples:
        if st.button(ex, use_container_width=True):
            st.session_state["question"] = ex

# ── Zone de question ─────────────────────────────────
question = st.text_area(
    "Posez votre question réglementaire",
    value=st.session_state.get("question", ""),
    height=100,
    placeholder="Ex: Mon application IA doit-elle se conformer à l'AI Act ?"
)

col1, col2 = st.columns([1, 5])
with col1:
    submit = st.button("Analyser ⚖️", type="primary", use_container_width=True)

# ── Traitement ───────────────────────────────────────
if submit and question.strip():
    with st.spinner("Analyse en cours..."):
        try:
            response = requests.post(
                f"{API_URL}/ask",
                json={"question": question},
                timeout=60
            ).json()

            # Réponse principale
            st.markdown("### 📋 Analyse juridique")
            st.markdown(response["answer"])

            st.markdown("---")

            # Deux colonnes : reformulation + sources
            col_left, col_right = st.columns(2)

            with col_left:
                st.markdown("### 🔄 Question reformulée")
                st.info(response["reformulated"])

            with col_right:
                st.markdown("### 📄 Sources utilisées")
                for chunk in response["chunks"]:
                    st.markdown(
                        f'<div class="chunk-card">'
                        f'<span class="source-badge">{chunk["source"]}</span> '
                        f'<span class="score-badge">Score : {chunk["score"]}</span> '
                        f'— Page {chunk["page"]}<br><br>'
                        f'{chunk["text"][:200]}...'
                        f'</div>',
                        unsafe_allow_html=True
                    )

        except Exception as e:
            st.error(f"Erreur : {e}")

elif submit:
    st.warning("Veuillez saisir une question.")