
import streamlit as st
import sqlite3
import requests
import json
import uuid
from pathlib import Path
from datetime import datetime

# ==================================================
# CONFIGURATION
# ==================================================

BASE = Path(__file__).parent
DATA = BASE / "data"
DATA.mkdir(exist_ok=True)

DB = DATA / "nexus_new.db"
OLLAMA = "http://127.0.0.1:11434"

st.set_page_config(
    page_title="NEXUS AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================================================
# DESIGN - NEXUS CLAIR ET MODERNE
# ==================================================

st.markdown("""
<style>
:root {
    color-scheme: light;
    --primary-color: #7969d9;
    --background-color: #edf0f6;
    --secondary-background-color: #e1e6f0;
    --text-color: #26334a;
}

/* Fond principal */
html, body, .stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
    background: #edf0f6 !important;
    color: #26334a !important;
}

/* Barre supérieure */
[data-testid="stHeader"] {
    background: #edf0f6 !important;
}

/* Sidebar */
[data-testid="stSidebar"],
[data-testid="stSidebarContent"] {
    background: #e0e6f1 !important;
    color: #26334a !important;
}

/* Textes */
.stApp h1, .stApp h2, .stApp h3,
.stApp h4, .stApp p, .stApp span,
.stApp label, .stApp li, .stApp strong {
    color: #26334a;
}

/* Champs de saisie */
.stApp input,
.stApp textarea,
[data-baseweb="input"] > div,
[data-baseweb="textarea"] > div {
    background: #fafbfe !important;
    color: #26334a !important;
    border-color: #cbd3e2 !important;
    border-radius: 9px !important;
}

/* Menus déroulants */
[data-baseweb="select"] > div,
[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"],
[role="option"] {
    background: #fafbfe !important;
    color: #26334a !important;
}

[role="option"]:hover,
[role="option"][aria-selected="true"] {
    background: #e5e0fa !important;
}

/* Boutons */
.stButton button,
.stDownloadButton button,
.stFormSubmitButton button {
    background: #7969d9 !important;
    color: #ffffff !important;
    border: 1px solid #7969d9 !important;
    border-radius: 9px !important;
    font-weight: 600 !important;
}

.stButton button:hover {
    background: #6857c4 !important;
    border-color: #6857c4 !important;
}

/* Messages du chat */
[data-testid="stChatMessage"] {
    background: #f8f9fc !important;
    border: 1px solid #dce1eb !important;
    border-radius: 12px !important;
    padding: 12px !important;
}

/* Zone de discussion */
[data-testid="stChatInput"],
[data-testid="stChatInput"] > div {
    background: #fafbfe !important;
    color: #26334a !important;
    border-color: #cbd3e2 !important;
}

/* Import de fichiers */
[data-testid="stFileUploader"],
[data-testid="stFileUploader"] section {
    background: #f7f8fc !important;
    color: #26334a !important;
    border-color: #cbd3e2 !important;
}

/* Alertes */
[data-testid="stAlert"],
[data-testid="stNotification"] {
    background: #f7f8fc !important;
    color: #26334a !important;
    border: 1px solid #dce1eb !important;
}

/* Tableaux */
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    background: #f8f9fc !important;
    color: #26334a !important;
}

/* Onglets */
.stTabs [data-baseweb="tab-list"] {
    background: #e1e6f0 !important;
}

.stTabs [data-baseweb="tab"] {
    color: #26334a !important;
}

/* Expandeurs */
[data-testid="stExpander"] {
    background: #f7f8fc !important;
    border: 1px solid #dce1eb !important;
    border-radius: 10px !important;
}

/* Métriques */
[data-testid="stMetric"] {
    background: #f8f9fc !important;
    border: 1px solid #dce1eb !important;
    border-radius: 12px !important;
    padding: 14px !important;
}

/* Code */
pre, code {
    background: #e3e8f2 !important;
    color: #34415a !important;
}

/* Cartes NEXUS */
.nexus-card {
    background: linear-gradient(120deg, #f9faff, #e8eafa) !important;
    border: 1px solid #d9dff0 !important;
    border-radius: 16px !important;
    padding: 24px !important;
    margin-bottom: 20px !important;
}

.nexus-card h1 {
    color: #51469d !important;
    margin-bottom: 5px !important;
}

.nexus-card p {
    color: #5d6880 !important;
}

/* Navigation */
[data-testid="stSidebar"] hr {
    border-color: #cbd3e2 !important;
}

/* Liens */
a {
    color: #6857c4 !important;
}

/* Séparateurs */
hr {
    border-color: #d4dbe8 !important;
}

/* Contenu */
.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# ==================================================
# BASE DE DONNEES
# ==================================================

def connect():
    return sqlite3.connect(DB, check_same_thread=False)

def init_db():
    with connect() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                created TEXT NOT NULL
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created TEXT NOT NULL
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                created TEXT NOT NULL
            )
        """)

init_db()

def new_conversation():
    cid = str(uuid.uuid4())
    with connect() as con:
        con.execute(
            "INSERT INTO conversations VALUES (?, ?, ?)",
            (cid, "Nouvelle conversation", datetime.now().isoformat())
        )
    return cid

def get_conversations():
    with connect() as con:
        return con.execute(
            "SELECT id, title FROM conversations ORDER BY created DESC"
        ).fetchall()

def get_messages(cid):
    with connect() as con:
        return con.execute(
            """SELECT role, content FROM messages
            WHERE conversation_id=? ORDER BY id""",
            (cid,)
        ).fetchall()

def save_message(cid, role, content):
    with connect() as con:
        con.execute(
            """INSERT INTO messages
            (conversation_id, role, content, created)
            VALUES (?, ?, ?, ?)""",
            (cid, role, content, datetime.now().isoformat())
        )

# ==================================================
# OLLAMA
# ==================================================

def get_models():
    try:
        response = requests.get(f"{OLLAMA}/api/tags", timeout=3)
        response.raise_for_status()
        return [m["name"] for m in response.json().get("models", [])]
    except requests.RequestException:
        return []

def generate(messages, model):
    try:
        response = requests.post(
            f"{OLLAMA}/api/chat",
            json={
                "model": model,
                "messages": messages,
                "stream": True
            },
            stream=True,
            timeout=(10, 180)
        )
        response.raise_for_status()

        for line in response.iter_lines():
            if line:
                data = json.loads(line.decode("utf-8"))
                content = data.get("message", {}).get("content", "")
                if content:
                    yield content

    except requests.RequestException as error:
        yield f"Erreur Ollama : {error}"
    except (ValueError, KeyError) as error:
        yield f"Erreur de réponse : {error}"

# ==================================================
# MEMOIRE
# ==================================================

def get_memory():
    with connect() as con:
        rows = con.execute(
            "SELECT content FROM memories ORDER BY id DESC LIMIT 20"
        ).fetchall()
    return "\n".join("- " + row[0] for row in rows)

def system_prompt():
    return (
        "Tu es NEXUS AI, un assistant intelligent, précis et utile. "
        "Réponds dans la langue de l'utilisateur. "
        "Informations mémorisées :\n" + get_memory()
    )

# ==================================================
# SESSION
# ==================================================

if "cid" not in st.session_state:
    st.session_state.cid = new_conversation()

if "model" not in st.session_state:
    st.session_state.model = "qwen3:8b"

available_models = get_models()

# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:
    st.markdown("# ✦ NEXUS AI")
    st.caption("TON ASSISTANT INTELLIGENT")

    page = st.radio(
        "Navigation",
        ["Chat", "Documents", "Studio", "Mémoire", "Paramètres"],
        label_visibility="collapsed"
    )

    st.divider()

    if available_models:
        st.success("Ollama connecté")
        model_index = (
            available_models.index(st.session_state.model)
            if st.session_state.model in available_models else 0
        )
        st.session_state.model = st.selectbox(
            "Modèle IA",
            available_models,
            index=model_index
        )
    else:
        st.warning("Ollama hors ligne")

    st.divider()
    st.markdown("**Conversations récentes**")

    if st.button("＋ Nouvelle conversation", use_container_width=True):
        st.session_state.cid = new_conversation()
        st.rerun()

    for cid, title in get_conversations()[:12]:
        if st.button(title, key=f"conversation_{cid}", use_container_width=True):
            st.session_state.cid = cid
            st.rerun()

    st.divider()
    st.caption("NEXUS AI · LOCAL")

# ==================================================
# CHAT
# ==================================================

if page == "Chat":
    st.markdown("""
    <div class="nexus-card">
        <h1>✦ NEXUS AI</h1>
        <p>Comment puis-je t'aider aujourd'hui ?</p>
    </div>
    """, unsafe_allow_html=True)

    cid = st.session_state.cid

    for role, content in get_messages(cid):
        with st.chat_message(role):
            st.markdown(content)

    prompt = st.chat_input("Écris ton message...")

    if prompt:
        if not available_models:
            st.error("Ollama est hors ligne.")
        else:
            if not get_messages(cid):
                with connect() as con:
                    con.execute(
                        "UPDATE conversations SET title=? WHERE id=?",
                        (prompt[:45], cid)
                    )

            save_message(cid, "user", prompt)

            with st.chat_message("user"):
                st.markdown(prompt)

            context = [
                {"role": "system", "content": system_prompt()}
            ]
            context.extend(
                {"role": role, "content": content}
                for role, content in get_messages(cid)[-20:]
            )

            with st.chat_message("assistant"):
                answer = st.write_stream(
                    generate(context, st.session_state.model)
                )

            if answer:
                save_message(cid, "assistant", answer)

# ==================================================
# DOCUMENTS
# ==================================================

elif page == "Documents":
    st.title("📄 Documents")
    st.write("Importe un fichier pour l'analyser avec NEXUS AI.")

    uploaded = st.file_uploader(
        "Choisir un document",
        type=["txt", "md", "pdf"]
    )

    if uploaded:
        try:
            if uploaded.name.lower().endswith(".pdf"):
                from pypdf import PdfReader
                import io

                reader = PdfReader(io.BytesIO(uploaded.getvalue()))
                content = "\n".join(
                    page.extract_text() or "" for page in reader.pages
                )
            else:
                content = uploaded.getvalue().decode(
                    "utf-8", errors="replace"
                )

            st.success("Document chargé.")
            st.text_area("Contenu du document", content, height=200)

            question = st.text_input("Ta question sur le document")

            if st.button("Analyser le document"):
                if not available_models:
                    st.error("Ollama est hors ligne.")
                elif question.strip():
                    with st.spinner("Analyse en cours..."):
                        st.write_stream(generate([
                            {"role": "system", "content": system_prompt()},
                            {
                                "role": "user",
                                "content": (
                                    "Analyse ce document :\n"
                                    + content[:18000]
                                    + "\nQuestion : " + question
                                )
                            }
                        ], st.session_state.model))

        except Exception as error:
            st.error(f"Erreur de lecture : {error}")

# ==================================================
# STUDIO
# ==================================================

elif page == "Studio":
    st.title("🎨 Studio créatif")
    st.write("Transforme tes idées en créations.")

    task = st.selectbox(
        "Type de création",
        [
            "Article",
            "Histoire",
            "Présentation",
            "Email",
            "Idée de projet",
            "Code informatique",
            "Autre"
        ]
    )

    subject = st.text_area("Décris ton idée", height=140)

    if st.button("✨ Générer", use_container_width=True):
        if not subject.strip():
            st.warning("Décris ton idée avant de générer.")
        elif not available_models:
            st.error("Ollama est hors ligne.")
        else:
            with st.spinner("Création en cours..."):
                st.write_stream(generate([
                    {"role": "system", "content": system_prompt()},
                    {
                        "role": "user",
                        "content": f"Crée un contenu de type {task} : {subject}"
                    }
                ], st.session_state.model))

# ==================================================
# MEMOIRE
# ==================================================

elif page == "Mémoire":
    st.title("🧠 Mémoire")
    st.write("Les informations enregistrées pourront être utilisées dans tes conversations.")

    note = st.text_area("Information à mémoriser")

    if st.button("Enregistrer"):
        if note.strip():
            with connect() as con:
                con.execute(
                    "INSERT INTO memories (content, created) VALUES (?, ?)",
                    (note.strip(), datetime.now().isoformat())
                )
            st.success("Information enregistrée.")
            st.rerun()
        else:
            st.warning("Écris une information.")

    st.divider()
    st.subheader("Informations enregistrées")

    with connect() as con:
        saved = con.execute(
            "SELECT id, content FROM memories ORDER BY id DESC"
        ).fetchall()

    if not saved:
        st.info("Aucune information enregistrée.")

    for mid, content in saved:
        col1, col2 = st.columns([5, 1])

        with col1:
            st.write(content)

        with col2:
            if st.button("Supprimer", key=f"memory_{mid}"):
                with connect() as con:
                    con.execute(
                        "DELETE FROM memories WHERE id=?", (mid,)
                    )
                st.rerun()

# ==================================================
# PARAMETRES
# ==================================================

elif page == "Paramètres":
    st.title("⚙️ Paramètres")

    st.subheader("Connexion IA")
    st.write("Serveur Ollama")
    st.code(OLLAMA)

    st.write(f"Modèle sélectionné : {st.session_state.model}")

    if available_models:
        st.success("Connexion opérationnelle.")
        st.subheader("Modèles installés")
        for model in available_models:
            st.write("• " + model)
    else:
        st.warning("Ollama ne répond pas.")
        st.code("ollama serve", language="powershell")

    st.divider()
    st.subheader("Stockage")
    st.write("Base de données NEXUS")
    st.code(str(DB))
    st.caption("L'ancienne base de données est conservée.")

    st.divider()
    st.subheader("À propos")
    st.markdown("""
    **NEXUS AI**

    Assistant intelligent local avec :

    - Conversations et historique
    - Analyse de documents PDF, TXT et MD
    - Studio de création
    - Mémoire personnalisée
    - Modèles locaux avec Ollama
    """)
