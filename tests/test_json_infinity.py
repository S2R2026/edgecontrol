import json
from app.modules.pipelines.repository import json_safe

def test_nonfinite_numbers_are_json_safe():
    value = {"interval": float("inf"), "nested": [float("-inf"), float("nan"), 2.0]}
    cleaned = json_safe(value)
    assert cleaned == {"interval": None, "nested": [None, None, 2.0]}
    assert json.loads(json.dumps(cleaned, allow_nan=False)) == cleaned

def test_legacy_nonfinite_json_can_be_sanitized():
    historic = json.loads('{"interval":Infinity,"other":NaN}')
    assert json_safe(historic) == {"interval": None, "other": None}


def test_flask_json_provider_handles_infinity_everywhere():
    from app import create_app
    from config import Config
    app = create_app(Config)
    encoded = app.json.dumps({"interval": float("inf"), "nested": [float("nan"), float("-inf")]})
    assert json.loads(encoded) == {"interval": None, "nested": [None, None]}
    assert "Infinity" not in encoded and "NaN" not in encoded
