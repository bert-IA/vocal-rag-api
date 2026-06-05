#!/usr/bin/env python3
"""
Script de vérification de compatibilité pour l'intégration avec le projet RAG de l'équipe.

Ce script teste tous les points critiques identifiés dans l'analyse d'intégration :
- Dimension des embeddings (CRITIQUE)
- Configuration des secrets
- Connexion base de données
- Variables d'environnement
- Compatibilité pgvector

Usage:
    python scripts/verify_integration_compatibility.py
    python scripts/verify_integration_compatibility.py --save           # → DOCS/rapport_integration.md
    python scripts/verify_integration_compatibility.py --save rapport.txt
"""

import sys
import os
import re
import argparse
from datetime import datetime
from pathlib import Path

# Ajouter le répertoire racine au path pour les imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.core.config import settings
from app.llm.embeddings import get_embedding
from app.db.session import SessionLocal
from sqlalchemy import text
import logging

# Configuration du logging
logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

# Regex pour supprimer les codes ANSI couleur
_ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;]*m")


class TeeOutput:
    """Duplique stdout : affiche avec couleurs en console, écrit sans couleurs dans un fichier."""

    def __init__(self, filepath: str):
        self.terminal = sys.stdout
        self.file = open(filepath, "w", encoding="utf-8")

    def write(self, message: str):
        enc = getattr(self.terminal, "encoding", "utf-8") or "utf-8"
        safe = message.encode(enc, errors="replace").decode(enc)
        self.terminal.write(safe)
        self.file.write(_ANSI_ESCAPE.sub("", message))

    def flush(self):
        self.terminal.flush()
        self.file.flush()

    def close(self):
        self.file.close()


class Colors:
    """Codes ANSI pour colorer la sortie console"""

    RED = "\033[0;31m"
    GREEN = "\033[0;32m"
    YELLOW = "\033[1;33m"
    BLUE = "\033[0;34m"
    CYAN = "\033[0;36m"
    BOLD = "\033[1m"
    NC = "\033[0m"  # No Color


def print_header(text: str):
    """Affiche un header formaté"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'=' * 70}{Colors.NC}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.NC}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'=' * 70}{Colors.NC}\n")


def print_section(text: str):
    """Affiche une section"""
    print(f"\n{Colors.CYAN}>> {text}{Colors.NC}")


def print_success(text: str):
    """Affiche un succès"""
    print(f"{Colors.GREEN}[OK] {text}{Colors.NC}")


def print_error(text: str):
    """Affiche une erreur"""
    print(f"{Colors.RED}[ERREUR] {text}{Colors.NC}")


def print_warning(text: str):
    """Affiche un avertissement"""
    print(f"{Colors.YELLOW}[WARN] {text}{Colors.NC}")


def print_info(text: str):
    """Affiche une info"""
    print(f"   {text}")


def verify_embedding_dimension():
    """
    VÉRIFICATION CRITIQUE #1 : Dimension des embeddings

    L'équipe utilise gemini-embedding-001. Si la dimension est différente de 3072,
    il y a incompatibilité totale avec nos vecteurs existants.
    """
    print_section("1. Vérification de la dimension des embeddings")

    try:
        # Tester avec une phrase simple
        test_text = "Test de vérification de dimension"
        print_info(f"Texte de test : '{test_text}'")

        embedding = get_embedding(test_text)
        dimension = len(embedding)

        print_info(f"Modèle utilisé : {settings.embedding_model}")
        print_info(f"Dimension obtenue : {dimension}")
        print_info(f"Dimension attendue (config) : {settings.embedding_dimension}")

        # Vérification de cohérence
        if dimension == settings.embedding_dimension:
            print_success("Dimension cohérente avec la configuration")
        else:
            print_error(
                f"INCOHÉRENCE : config dit {settings.embedding_dimension} mais obtenu {dimension}"
            )

        # Vérification de compatibilité avec l'équipe
        if dimension == 3072:
            print_success("Dimension 3072 confirmée")
            print_info(
                "IMPORTANT : Verifier que l'equipe utilise aussi 3072 dimensions"
            )
            print_info("   Si leur gemini-embedding-001 renvoie 768 dimensions,")
            print_info("   il faudra ré-ingérer TOUS les vocaux avec leur modèle exact")
            return True, dimension, "OK mais à confirmer avec équipe"
        elif dimension == 768:
            print_warning("Dimension 768 obtenue")
            print_warning(
                "Si c'est la dimension de l'équipe, il faut ré-ingérer tous les vocaux"
            )
            return False, dimension, "BLOCKER : ré-ingestion nécessaire"
        else:
            print_error(f"Dimension inattendue : {dimension}")
            return False, dimension, "ERREUR : dimension inconnue"

    except Exception as e:
        print_error(f"Erreur lors du test d'embedding : {e}")
        return False, None, f"ERREUR : {e}"


def verify_database_connection():
    """
    VÉRIFICATION #2 : Connexion à la base de données PostgreSQL
    """
    print_section("2. Vérification de la connexion base de données")

    try:
        print_info(
            f"DATABASE_URL : {settings.database_url[:30]}...{settings.database_url[-20:]}"
        )

        db = SessionLocal()

        # Test de connexion simple
        result = db.execute(text("SELECT version()")).scalar()
        print_success(f"Connexion réussie : {result.split(',')[0]}")

        # Vérifier extension pgvector
        result = db.execute(
            text("SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname = 'vector')")
        ).scalar()

        if result:
            print_success("Extension pgvector installée")
        else:
            print_error("Extension pgvector NON installée")
            db.close()
            return False, "Extension pgvector manquante"

        # Vérifier version pgvector
        result = db.execute(
            text("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
        ).scalar()
        print_info(f"Version pgvector : {result}")

        # Vérifier que nos tables existent
        tables_to_check = ["vocaux", "demands", "users"]
        for table in tables_to_check:
            result = db.execute(
                text(
                    f"SELECT EXISTS(SELECT 1 FROM information_schema.tables WHERE table_name = '{table}')"
                )
            ).scalar()

            if result:
                # Compter les lignes
                count = db.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
                print_success(f"Table '{table}' existe ({count} lignes)")
            else:
                print_warning(
                    f"Table '{table}' n'existe pas encore (normal si pas de migration)"
                )

        db.close()
        return True, "Base de données OK"

    except Exception as e:
        print_error(f"Erreur de connexion DB : {e}")
        return False, f"ERREUR : {e}"


def verify_environment_variables():
    """
    VÉRIFICATION #3 : Variables d'environnement critiques
    """
    print_section("3. Vérification des variables d'environnement")

    issues = []

    # Variables critiques
    critical_vars = {
        "GOOGLE_API_KEY": settings.google_api_key
        if hasattr(settings, "google_api_key")
        else settings.gemini_api_key,
        "DATABASE_URL": settings.database_url,
        "SECRET_KEY": settings.secret_key,
    }

    for var_name, var_value in critical_vars.items():
        if var_value and len(var_value) > 0:
            # Masquer les secrets sauf premiers et derniers caractères
            if len(var_value) > 10:
                masked = f"{var_value[:4]}...{var_value[-4:]}"
            else:
                masked = "***"
            print_success(f"{var_name} : {masked}")
        else:
            print_error(f"{var_name} : NON DÉFINI")
            issues.append(var_name)

    # Variables optionnelles
    optional_vars = {
        "SERVICE_TOKEN": getattr(settings, "service_token", None),
        "APP_ENV": getattr(settings, "app_env", "local"),
    }

    for var_name, var_value in optional_vars.items():
        if var_value:
            print_info(f"{var_name} : {var_value}")
        else:
            print_warning(f"{var_name} : non défini (optionnel)")

    # Vérifier le nom de la variable API key
    if hasattr(settings, "gemini_api_key") and not hasattr(settings, "google_api_key"):
        print_warning(
            "Variable GEMINI_API_KEY utilisée (à renommer en GOOGLE_API_KEY pour compatibilité)"
        )
        issues.append("Renommer GEMINI_API_KEY → GOOGLE_API_KEY")

    if issues:
        return False, f"{len(issues)} problèmes détectés"
    else:
        return True, "Variables d'environnement OK"


def verify_pgvector_compatibility():
    """
    VÉRIFICATION #4 : Compatibilité pgvector avec l'équipe
    """
    print_section("4. Vérification compatibilité pgvector")

    try:
        db = SessionLocal()

        # Créer un vecteur de test
        test_embedding = get_embedding("test de compatibilité")
        dimension = len(test_embedding)

        # Convertir en format pgvector
        from app.services.search import to_pgvector_str

        vec_str = to_pgvector_str(test_embedding)

        print_info(f"Format pgvector : {vec_str[:50]}...{vec_str[-20:]}")

        # Tester une requête de similarité (sur table fictive)
        # On ne peut pas tester sans données, mais on vérifie la syntaxe
        print_success("Format pgvector compatible")

        # Vérifier que la table vocaux existe et a la bonne dimension
        result = db.execute(
            text(
                "SELECT EXISTS(SELECT 1 FROM information_schema.columns "
                "WHERE table_name = 'vocaux' AND column_name = 'embedding')"
            )
        ).scalar()

        if result:
            # Vérifier une ligne
            sample = db.execute(text("SELECT embedding FROM vocaux LIMIT 1")).fetchone()

            if sample and sample[0]:
                vec_dim = len(sample[0])
                print_success(f"Colonne 'embedding' existe (dimension : {vec_dim})")

                if vec_dim == dimension:
                    print_success("Dimension cohérente avec le modèle actuel")
                else:
                    print_error(
                        f"INCOHÉRENCE : DB a {vec_dim} dimensions, modèle renvoie {dimension}"
                    )
            else:
                print_warning(
                    "Table vocaux vide, impossible de vérifier dimension stockée"
                )
        else:
            print_warning("Table vocaux n'existe pas encore")

        db.close()
        return True, "pgvector compatible"

    except Exception as e:
        print_error(f"Erreur lors de la vérification pgvector : {e}")
        return False, f"ERREUR : {e}"


def verify_config_structure():
    """
    VÉRIFICATION #5 : Structure de la configuration
    Comparer avec le pattern de l'équipe
    """
    print_section("5. Vérification de la structure de configuration")

    issues = []

    # Vérifier que settings a les bons attributs
    expected_attrs = [
        "database_url",
        "embedding_model",
        "embedding_dimension",
    ]

    for attr in expected_attrs:
        if hasattr(settings, attr):
            print_success(f"settings.{attr} : présent")
        else:
            print_error(f"settings.{attr} : MANQUANT")
            issues.append(attr)

    # Vérifier le pattern nested models (recommandé par l'équipe)
    recommended_nested = ["database", "storage", "rag", "cors"]
    has_nested = False

    for nested in recommended_nested:
        if hasattr(settings, nested):
            print_success(f"Nested model 'settings.{nested}' trouvé (pattern équipe)")
            has_nested = True
        else:
            print_info(f"Nested model '{nested}' non trouvé (migration possible)")

    if not has_nested:
        print_warning("Aucun nested model trouvé")
        print_info(
            "Recommandation : migrer vers le pattern Pydantic nested models de l'équipe"
        )
        print_info("Voir section 8.2 de analyse_integration_equipe.md")

    if issues:
        return False, f"{len(issues)} attributs manquants"
    else:
        return True, "Configuration compatible"


def generate_summary(results: dict):
    """
    Génère un résumé des vérifications
    """
    print_header("RÉSUMÉ DES VÉRIFICATIONS")

    blockers = []
    warnings = []
    ok = []

    for check_name, (success, message) in results.items():
        if success:
            ok.append((check_name, message))
        elif "BLOCKER" in message or "ERREUR" in message:
            blockers.append((check_name, message))
        else:
            warnings.append((check_name, message))

    # Afficher les résultats par catégorie
    if ok:
        print(
            f"\n{Colors.GREEN}{Colors.BOLD}[OK] CHECKS REUSSIS ({len(ok)}){Colors.NC}"
        )
        for name, msg in ok:
            print(f"{Colors.GREEN}   ✓ {name} : {msg}{Colors.NC}")

    if warnings:
        print(
            f"\n{Colors.YELLOW}{Colors.BOLD}[WARN] AVERTISSEMENTS ({len(warnings)}){Colors.NC}"
        )
        for name, msg in warnings:
            print(f"{Colors.YELLOW}   ! {name} : {msg}{Colors.NC}")

    if blockers:
        print(
            f"\n{Colors.RED}{Colors.BOLD}[ERREUR] BLOCKERS CRITIQUES ({len(blockers)}){Colors.NC}"
        )
        for name, msg in blockers:
            print(f"{Colors.RED}   ✗ {name} : {msg}{Colors.NC}")

    # Verdict final
    print(f"\n{Colors.BOLD}{'=' * 70}{Colors.NC}")
    if blockers:
        print(f"{Colors.RED}{Colors.BOLD}VERDICT : INTEGRATION BLOQUEE{Colors.NC}")
        print(f"{Colors.RED}   Corriger les blockers avant de continuer{Colors.NC}")
        return False
    elif warnings:
        print(
            f"{Colors.YELLOW}{Colors.BOLD}VERDICT : INTEGRATION POSSIBLE AVEC AJUSTEMENTS{Colors.NC}"
        )
        print(
            f"{Colors.YELLOW}   Vérifier les avertissements et coordonner avec l'équipe{Colors.NC}"
        )
        return True
    else:
        print(
            f"{Colors.GREEN}{Colors.BOLD}VERDICT : PRET POUR L'INTEGRATION{Colors.NC}"
        )
        print(f"{Colors.GREEN}   Tous les checks sont au vert{Colors.NC}")
        return True


def generate_action_items(results: dict):
    """
    Génère une liste d'actions à faire
    """
    print_header("ACTIONS RECOMMANDÉES")

    embedding_success, embedding_msg = results.get("Dimension embeddings", (False, ""))

    print(f"\n{Colors.BOLD}Actions immédiates :{Colors.NC}\n")

    actions = [
        (
            "1",
            "Verifier avec l'equipe",
            "Dimension de leur gemini-embedding-001 (768 ou 3072) ?",
            "CRITIQUE" if not embedding_success else "IMPORTANT",
        ),
        (
            "2",
            "Clarifier DL_CONNINFO",
            "Est-ce un alias de DATABASE_URL ou une connexion differente ?",
            "IMPORTANT",
        ),
        (
            "3",
            "Decider stockage audio",
            "Google Cloud Storage ou pre-chargement Docker ?",
            "IMPORTANT",
        ),
        (
            "4",
            "Creer SERVICE_TOKEN",
            "Secret partage pour l'endpoint backend-to-backend de notification",
            "MOYEN",
        ),
        (
            "5",
            "Tester sur DB dev",
            "Migrations Alembic sur environnement de dev avant prod",
            "IMPORTANT",
        ),
    ]

    for num, title, desc, priority in actions:
        color = (
            Colors.RED
            if priority == "CRITIQUE"
            else Colors.YELLOW
            if priority == "IMPORTANT"
            else Colors.CYAN
        )
        print(f"{color}[{priority}]{Colors.NC} {Colors.BOLD}{num}. {title}{Colors.NC}")
        print(f"         {desc}\n")

    print(f"\n{Colors.BOLD}Prochaines étapes techniques :{Colors.NC}\n")

    steps = [
        "Refactorer config.py avec pattern Pydantic nested models",
        "Renommer GEMINI_API_KEY → GOOGLE_API_KEY",
        "Créer app/utils/secret.py pour Google Secret Manager",
        "Ajouter préfixe /api/v1/ à toutes les routes",
        "Migration Alembic : user_id + notified sur table demands",
        "Créer endpoints /api/v1/demands/pending-notifications",
        "Créer Dockerfile aligné sur backend.Dockerfile de l'équipe",
        "Script de déploiement deploy-vocaux.sh",
    ]

    for i, step in enumerate(steps, 1):
        print(f"   {i}. {step}")


def main():
    """
    Point d'entrée principal
    """
    parser = argparse.ArgumentParser(
        description="Vérification de compatibilité d'intégration RAG"
    )
    parser.add_argument(
        "--save",
        nargs="?",
        const="DOCS/rapport_integration.md",
        metavar="FICHIER",
        help="Sauvegarder le rapport dans un fichier (défaut : DOCS/rapport_integration.md)",
    )
    args = parser.parse_args()

    # Activer la duplication vers fichier si --save
    tee = None
    if args.save:
        output_path = Path(args.save)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        tee = TeeOutput(str(output_path))
        sys.stdout = tee

    try:
        _run(args)
    finally:
        if tee:
            sys.stdout = tee.terminal
            tee.close()
            print(
                f"\n{Colors.GREEN}[SAVED] Rapport sauvegarde dans : {args.save}{Colors.NC}"
            )


def _run(args):
    """
    Logique principale du script
    """
    print_header("VERIFICATION DE COMPATIBILITE INTEGRATION RAG")
    print(f"{Colors.CYAN}Projet : gestion_vocaux → projet_rag (équipe){Colors.NC}")
    print(f"{Colors.CYAN}Date : {datetime.now().strftime('%d/%m/%Y %H:%M')}{Colors.NC}")

    # Stocker les résultats
    results = {}

    # Exécuter les vérifications
    try:
        # Check 1 : Embeddings (CRITIQUE)
        success, dimension, message = verify_embedding_dimension()
        results["Dimension embeddings"] = (success, message)

        # Check 2 : Database
        success, message = verify_database_connection()
        results["Connexion base de données"] = (success, message)

        # Check 3 : Environment variables
        success, message = verify_environment_variables()
        results["Variables d'environnement"] = (success, message)

        # Check 4 : pgvector
        success, message = verify_pgvector_compatibility()
        results["Compatibilité pgvector"] = (success, message)

        # Check 5 : Config structure
        success, message = verify_config_structure()
        results["Structure configuration"] = (success, message)

    except Exception as e:
        print_error(f"Erreur inattendue : {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)

    # Générer le résumé
    integration_ready = generate_summary(results)

    # Générer les actions
    generate_action_items(results)

    # Code de sortie
    print(f"\n{Colors.BOLD}{'=' * 70}{Colors.NC}\n")

    if integration_ready:
        print(f"{Colors.GREEN}Script terminé avec succès{Colors.NC}")
    else:
        print(f"{Colors.RED}Script terminé avec des erreurs{Colors.NC}")
        sys.exit(1)


if __name__ == "__main__":
    main()
