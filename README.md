# ✦ NEXUS AI

### Votre assistant intelligent local

NEXUS AI est un assistant intelligent conçu pour fonctionner localement sur un ordinateur grâce à l'intelligence artificielle.

## 🚀 Fonctionnalités

- 💬 Discussion avec une intelligence artificielle
- 📄 Analyse de documents PDF, TXT et Markdown
- 🎨 Studio de création de contenu
- 🧠 Mémoire personnalisée
- 💾 Historique des conversations
- 🔒 Stockage local des données avec SQLite

## 🛠️ Technologies

- Python
- Streamlit
- Ollama
- Qwen 3 (8B)
- SQLite

## ⚙️ Installation

### 1. Installer les logiciels nécessaires

- [Python](https://www.python.org/)
- [Ollama](https://ollama.com/)

### 2. Télécharger le modèle IA

```bash
ollama pull qwen3:8b
```

### 3. Récupérer le projet

```bash
git clone https://github.com/ismouu9/NEXUS-AI.git
cd NEXUS-AI
```

### 4. Installer les dépendances

```bash
python -m venv .venv
```

Sur Windows :

```powershell
.venv\Scripts\activate
```

Puis :

```bash
pip install -r requirements.txt
```

### 5. Démarrer NEXUS AI

```bash
python -m streamlit run app.py
```

L'application sera accessible sur http://localhost:8501.

## 🧠 Fonctionnement

NEXUS AI utilise Ollama pour exécuter un modèle d'intelligence artificielle directement sur la machine de l'utilisateur.

Les conversations et les informations mémorisées sont stockées localement dans une base de données SQLite.

## 🏆 Projet

Développé dans le cadre d'un concours d'innovation et d'intelligence artificielle.

**Auteur : ismouu9**
