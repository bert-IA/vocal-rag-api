# Gestion Vocaux — Backend

API REST FastAPI pour la recherche intelligente de ressources audio sur la cyberviolence chez les jeunes.

Le système permet de poser une question en langage naturel, de récupérer les audios les plus pertinents via RAG (pgvector + Gemini), et de capturer les besoins non satisfaits pour notification à l'équipe.

---

## Stack

- **Python 3.12** + **FastAPI**
- **PostgreSQL** + extension **pgvector** (recherche sémantique)
- **SQLAlchemy** + **Alembic** (ORM + migrations)
- **Google Gemini** (embeddings + génération de réponse)
- **pytest** (tests)

---

## Prérequis

- Python 3.12
- PostgreSQL avec l'extension pgvector installée
- Une clé API Google Gemini

---

## Installation

```bash
# Cloner le dépôt et se placer à la racine
git clone <url-du-repo>
cd gestion_vocaux

# Créer et activer l'environnement virtuel
python3 -m venv .venv
source .venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt
```

---

## Variables d'environnement

Copier `.env.example` en `.env` et remplir les valeurs :

```bash
cp .env.example .env
```

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | URL de connexion PostgreSQL (ex: `postgresql://user:password@localhost/db_name`) |
| `GOOGLE_API_KEY` | Clé API Google (partagée avec le projet équipe) |

---

## Migrations

```bash
# Appliquer toutes les migrations
alembic upgrade head

# Créer une nouvelle migration après modification d'un modèle
alembic revision --autogenerate -m "description"
```

---

## Lancer le serveur

```bash
uvicorn app.main:app --reload
```

L'API est disponible sur `http://localhost:8000`.  
La documentation interactive Swagger est disponible sur `http://localhost:8000/docs`.

---

## Lancer les tests

```bash
pytest
```

Pour un fichier spécifique :

```bash
pytest tests/test_auth.py -v
```

---

## Routes API

| Méthode | Route | Auth | Description |
|---------|-------|------|-------------|
| `GET` | `/health` | Non | Vérification que l'API est en ligne |
| `POST` | `/auth/login` | Non | Authentification admin — retourne un JWT |
| `POST` | `/vocaux/search` | Non | Recherche RAG + génération de réponse |
| `GET` | `/demands/` | JWT admin | Liste des demandes (filtrable par statut) |
| `PUT` | `/demands/{id}` | JWT admin | Mise à jour du statut d'une demande |

Les routes protégées nécessitent un header `Authorization: Bearer <token>`.

---

## Structure du projet

```
app/
├── api/
│   ├── dependencies.py       # get_current_admin (protection JWT)
│   └── routes/               # auth, demands, health, vocaux
├── core/
│   ├── config.py             # Variables d'environnement (pydantic-settings)
│   └── security.py           # JWT + hachage de mot de passe
├── db/
│   ├── crud/                 # Accès données (user, vocal, demand)
│   ├── models/               # Modèles SQLAlchemy
│   └── session.py            # get_db (dépendance FastAPI)
├── llm/
│   ├── client.py             # Initialisation client Gemini
│   ├── embeddings.py         # get_embedding()
│   ├── generation.py         # generate_response()
│   └── transcription.py      # transcribe_audio()
├── schemas/                  # Modèles Pydantic (contrats API)
├── services/
│   ├── ingestion.py          # Pipeline ingestion audio
│   ├── notification.py       # Enregistrement demande en base
│   ├── rag.py                # Orchestration RAG complète
│   ├── search.py             # Recherche sémantique pgvector
│   └── structuration_demand.py  # Extraction structurée via Gemini
└── storage/
    └── local.py              # Accès fichiers locaux
scripts/
├── create_admin.py           # Créer un utilisateur admin
├── ingest_all.py             # Ingérer tous les fichiers audio du dossier datas/
└── export_vocaux_to_csv.py   # Export CSV de la base vocaux
migrations/                   # Migrations Alembic
tests/                        # Tests pytest
datas/                        # Fichiers audio source (non versionnés)
```

---

## Créer un compte admin

```bash
python scripts/create_admin.py
```

---

## Ingérer les fichiers audio

Placer les fichiers `.mp3` dans le dossier `datas/`, puis :

```bash
python scripts/ingest_all.py
```
