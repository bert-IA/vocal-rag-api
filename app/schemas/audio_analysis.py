from pydantic import BaseModel


class AudioAnalysisResult(BaseModel):
    transcription: str
    main_theme: str
    sub_themes: list[str]
