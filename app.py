import streamlit as st
import os
import time
from src.retrieval import get_retriever
from src.generation import generate_response
from src.safety_layer import check_emergency, get_medical_disclaimer

# Configuration de la page
st.set_page_config(
    page_title="Assistance Médicale - Croix-Rouge Style",
    page_icon="🚑",
    layout="wide"
)

# Constantes de Design Impératives
COLOR_BASE = "#FFFFFF"
COLOR_BG = "#F8F9FA"
COLOR_ACTION = "#0056b3"
COLOR_ALERT_RED = "#dc3545"
COLOR_ALERT_BG = "#F8D7DA"
COLOR_USER_BUBBLE = "#EBF5FB"
COLOR_ASSISTANT_BUBBLE = "#F1F3F5"
COLOR_TEXT_MAIN = "#343A40"
COLOR_TEXT_SECOND = "#6C757D"

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
    }}

    /* Fond de page général */
    .stApp {{
        background-color: {COLOR_BG};
    }}

    .main .block-container {{
        background-color: {COLOR_BASE};
        padding: 2rem 3rem;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.02);
    }}

    /* Bulles de chat stylisées */
    .stChatMessage {{
        padding: 1.2rem;
        border-radius: 15px;
        margin-bottom: 1rem;
        border: none;
    }}

    /* Message Utilisateur - Spécifique */
    [data-testid="stChatMessageUser"] {{
        background-color: {COLOR_USER_BUBBLE} !important;
        color: {COLOR_TEXT_MAIN} !important;
        margin-left: 15% !important;
        border-radius: 15px 15px 0px 15px !important;
    }}
    
    [data-testid="stChatMessageUser"] p {{
        color: {COLOR_TEXT_MAIN} !important;
        font-weight: 400;
    }}

    /* Message Assistant - Spécifique */
    [data-testid="stChatMessageAssistant"] {{
        background-color: {COLOR_ASSISTANT_BUBBLE} !important;
        color: {COLOR_TEXT_MAIN} !important;
        margin-right: 15% !important;
        border-radius: 15px 15px 15px 0px !important;
    }}

    /* Alertes de sécurité - Strict Design */
    .emergency-frame {{
        border: 1px solid {COLOR_ALERT_RED} !important;
        background-color: {COLOR_ALERT_BG} !important;
        padding: 15px;
        border-radius: 12px;
        color: {COLOR_TEXT_MAIN};
        margin-bottom: 10px;
        display: flex;
        align-items: center;
        gap: 12px;
    }}
    
    .emergency-icon {{
        color: {COLOR_ALERT_RED};
        font-size: 1.5rem;
    }}

    /* Skeleton Loader */
    .skeleton-line {{
        height: 12px;
        background-color: #eee;
        border-radius: 6px;
        margin: 8px 0;
        position: relative;
        overflow: hidden;
    }}

    .skeleton-line::after {{
        content: "";
        position: absolute;
        top: 0; left: 0;
        width: 100%; height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.6), transparent);
        animation: skeleton-sweep 1.5s infinite;
    }}

    @keyframes skeleton-sweep {{
        0% {{ transform: translateX(-100%); }}
        100% {{ transform: translateX(100%); }}
    }}

    /* Metrics Bar Discrète */
    .metrics-bar {{
        display: flex;
        gap: 15px;
        margin-top: 8px;
        padding-top: 8px;
        border-top: 1px solid rgba(0,0,0,0.05);
        font-size: 0.7rem;
        color: {COLOR_TEXT_SECOND};
    }}

    /* Sidebar Epurée */
    section[data-testid="stSidebar"] {{
        background-color: #FFFFFF !important;
        border-right: 1px solid #E9ECEF;
    }}
    
    .sidebar-section-title {{
        font-size: 0.85rem;
        font-weight: 600;
        color: {COLOR_TEXT_SECOND};
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 15px;
        display: flex;
        align-items: center;
        gap: 8px;
    }}

    .pdf-item {{
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 8px;
        font-size: 0.85rem;
        color: {COLOR_TEXT_MAIN};
        border-radius: 8px;
        transition: background 0.2s;
    }}
    
    .pdf-item:hover {{
        background-color: {COLOR_BG};
    }}

    /* Bouton Nouvelle Urgence */
    .stButton>button {{
        width: 100%;
        background-color: white !important;
        color: {COLOR_ACTION} !important;
        border: 1px solid #DEE2E6 !important;
        border-radius: 8px !important;
        font-size: 0.9rem !important;
        padding: 0.5rem !important;
    }}
    
    .stButton>button:hover {{
        border-color: {COLOR_ACTION} !important;
        background-color: #F8FBFF !important;
    }}

    /* Ajustement titres */
    h1 {{ font-weight: 600; color: {COLOR_TEXT_MAIN}; font-size: 1.8rem !important; }}
    h2 {{ font-weight: 500; color: {COLOR_TEXT_MAIN}; font-size: 1.4rem !important; }}
    
    .stChatInputContainer {{
        background-color: transparent !important;
    }}
</style>
""", unsafe_allow_html=True)

# Initialisation
if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'retriever' not in st.session_state:
    try:
        st.session_state.retriever = get_retriever()
    except Exception as e:
        st.error(f"Erreur technique : {e}")
        st.stop()

# --- SIDEBAR Epurée ---
with st.sidebar:
    st.markdown('<div style="padding: 1rem 0;"></div>', unsafe_allow_html=True)
    
    # Nouvelle Urgence
    if st.button("💬 Nouvelle Urgence"):
        st.session_state.messages = []
        st.rerun()

    st.markdown('<div style="margin: 2rem 0;"></div>', unsafe_allow_html=True)
    
    # Bibliothèque Médicale
    st.markdown(f'<div class="sidebar-section-title">📄 Bibliothèque Médicale</div>', unsafe_allow_html=True)
    raw_path = "data/raw"
    if os.path.exists(raw_path):
        files = [f for f in os.listdir(raw_path) if f.endswith('.pdf')]
        for f in files:
            st.markdown(f'<div class="pdf-item"><span>📄</span><span>{f[:28]}...</span></div>', unsafe_allow_html=True)
    
    st.markdown('<div style="height: 200px;"></div>', unsafe_allow_html=True)
    st.caption("Assistant Sécurisé v2.1")
    st.caption("Modèle : Llama 3 (Ollama Local)")

# --- MAIN AREA ---
st.title("🚑 Assistant Médical Intelligent")
st.markdown(f'<p style="color:{COLOR_TEXT_SECOND};">Aide au diagnostic et protocoles de premiers secours</p>', unsafe_allow_html=True)

# Affichage des messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Metrics Bar si assistant
        if message["role"] == "assistant" and "metrics" in message:
            m = message["metrics"]
            st.markdown(f"""
            <div class="metrics-bar">
                <span>⏱️ Réponse : {m['total_time']}s</span>
                <span>⚡ Débit : {m['words_per_second']} w/s</span>
                <span>📂 Source : Protocoles Indexés</span>
            </div>
            """, unsafe_allow_html=True)

# Saisie
if prompt := st.chat_input("Décrivez la situation d'urgence..."):
    # Utilisateur
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Assistant
    with st.chat_message("assistant"):
        # Skeleton Loader Container
        response_placeholder = st.empty()
        
        # 1. Safety Layer
        emergency_alert = ""
        if check_emergency(prompt):
            emergency_alert = f"""
            <div class="emergency-frame">
                <span class="emergency-icon">⚠️</span>
                <div>
                    <strong>SITUATION CRITIQUE DÉTECTÉE</strong><br>
                    <span style="font-size: 0.9em;">Veuillez contacter immédiatement le <strong>15</strong> ou le <strong>112</strong>.</span>
                </div>
            </div>
            """
            st.markdown(emergency_alert, unsafe_allow_html=True)

        # 2. Animation de chargement progressive
        with response_placeholder.container():
            st.markdown('<div class="skeleton-line" style="width: 100%;"></div>', unsafe_allow_html=True)
            st.markdown('<div class="skeleton-line" style="width: 85%;"></div>', unsafe_allow_html=True)
            st.markdown('<div class="skeleton-line" style="width: 60%;"></div>', unsafe_allow_html=True)

        try:
            # 3. Génération RAG
            result = generate_response(prompt, st.session_state.retriever)
            answer = result["answer"]
            metrics = result["metrics"]

            # Affichage de la réponse (remplace le skeleton)
            response_placeholder.markdown(answer)
            
            # Metrics Bar
            if metrics:
                st.markdown(f"""
                <div class="metrics-bar">
                    <span>⏱️ Réponse : {metrics['total_time']}s</span>
                    <span>⚡ Débit : {metrics['words_per_second']} w/s</span>
                    <span>📂 Source : Protocoles Officiels</span>
                </div>
                """, unsafe_allow_html=True)
            
            # Disclaimer
            st.caption(get_medical_disclaimer())

            # Sauvegarde
            st.session_state.messages.append({
                "role": "assistant", 
                "content": answer, 
                "metrics": metrics
            })

        except Exception as e:
            response_placeholder.error(f"Une erreur système est survenue lors de la génération locale : {e}")
