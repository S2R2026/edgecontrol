"""Strict JSON conversion for computed non-finite floating-point values."""
import math

def json_safe(value):
    """Replace NaN and +/-Infinity recursively by JSON null. Do not mutate inputs."""
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, dict):
        return {key: json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(item) for item in value]
    return value
