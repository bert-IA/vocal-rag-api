import pytest
from pathlib import Path
from app.services.ingestion import parse_filename


cases = [
    ("ADU_001.mp3", "adulte", None),
    ("ENF_TOU_001.mp3", "enfant", ["tous âges"]),
    ("ENF_M11_001.mp3", "enfant", ["moins de 11 ans"]),
    ("ENF_124_001.mp3", "enfant", ["11 à 15 ans"]),
    ("ENF_P15_001.mp3", "enfant", ["plus de 15 ans"]),
    ("ENF_M11_124_001.mp3", "enfant", ["moins de 11 ans", "11 à 15 ans"]),
    ("INCONNU_001.mp3", None, None),
]


@pytest.mark.parametrize(
    "filename, expected_audience, expected_age_group", cases, ids=[c[0] for c in cases]
)
def test_parse_filename(filename, expected_audience, expected_age_group):
    audience, age_group = parse_filename(Path(filename))
    assert audience == expected_audience
    assert age_group == expected_age_group
