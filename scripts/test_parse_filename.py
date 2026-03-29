from pathlib import Path
from app.services.ingestion import parse_filename


def test_parse_filename():
    cases = [
        ("ADU_001.mp3", ("adulte", None)),
        ("ENF_TOU_001.mp3", ("enfant", ["tous âges"])),
        ("ENF_M11_001.mp3", ("enfant", ["moins de 11 ans"])),
        ("ENF_124_001.mp3", ("enfant", ["11 à 15 ans"])),
        ("ENF_P15_001.mp3", ("enfant", ["plus de 15 ans"])),
        ("ENF_M11_124_001.mp3", ("enfant", ["moins de 11 ans", "11 à 15 ans"])),
        (
            "ENF_M11_124_P15_001.mp3",
            ("enfant", ["moins de 11 ans", "11 à 15 ans", "plus de 15 ans"]),
        ),
    ]
    for file_name, expected in cases:
        result = parse_filename(Path(file_name))  # <-- conversion ici
        assert result == expected, f"{file_name}: attendu {expected}, obtenu {result}"
    print("Tous les tests parse_filename sont OK !")


if __name__ == "__main__":
    test_parse_filename()
