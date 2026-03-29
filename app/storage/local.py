from pathlib import Path

DATAS_DIR = Path("datas")


def list_files() -> list[Path]:
    """
    Retourne la liste des fichiers audio du dossier DATAS_DIR
    """
    return [
        f
        for f in DATAS_DIR.iterdir()
        if f.is_file() and f.suffix in [".mp4", ".ogg", ".mp3"]
    ]


def get_file_path(nom_fichier: str) -> Path:
    """
    retourne le Path complet d'un fichier à partir de son nom
    """
    return Path(DATAS_DIR) / nom_fichier
