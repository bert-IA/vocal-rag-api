import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import csv
from app.core.config import settings
from sqlalchemy import create_engine, text

# Connexion à la base de données
engine = create_engine(settings.database_url)

# Requête à exécuter
QUERY = """
SELECT id, file_name, duration_seconds, main_theme, sub_themes, audience, age_group
FROM vocaux
"""

# Fichier de sortie
OUTPUT_FILE = "vocaux_export.csv"


def export_to_csv():
    with engine.connect() as conn:
        result = conn.execute(text(QUERY))
        headers = result.keys()
        rows = result.fetchall()
        with open(OUTPUT_FILE, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            for row in rows:
                new_row = []
                for header, item in zip(headers, row):
                    if header in ("age_group", "sub_themes"):
                        if isinstance(item, list):
                            new_row.append(", ".join(item))
                        elif item is None:
                            new_row.append("")
                        else:
                            new_row.append(str(item))
                    else:
                        new_row.append(item)
                writer.writerow(new_row)
    print(f"Export terminé : {OUTPUT_FILE}")


if __name__ == "__main__":
    export_to_csv()
