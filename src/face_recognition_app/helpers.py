import math


def face_confidence(face_distance: float, face_match_threshold: float = 0.6) -> str:
    """Return a human-readable confidence percentage for a face distance."""
    distance_range = 1.0 - face_match_threshold
    linear_value = (1.0 - face_distance) / (distance_range * 2.0)

    if face_distance > face_match_threshold:
        return f"{round(linear_value * 100, 2)}%"

    adjusted = (
        linear_value
        + ((1.0 - linear_value) * math.pow((linear_value - 0.5) * 2, 0.2))
    ) * 100
    return f"{round(adjusted, 2)}%"
