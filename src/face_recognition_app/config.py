import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    faces_dir: str = os.getenv("FACES_DIR", "faces")
    camera_index: int = int(os.getenv("CAMERA_INDEX", "0"))
    match_threshold: float = float(os.getenv("FACE_MATCH_THRESHOLD", "0.6"))
    frame_scale: float = float(os.getenv("FRAME_SCALE", "0.25"))


def load_settings() -> Settings:
    return Settings()
