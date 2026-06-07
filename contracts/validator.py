import json
from pathlib import Path

try:
    import jsonschema
except ImportError:
    raise RuntimeError(
        "Install dependency: pip install jsonschema"
    )

BASE = Path(__file__).parent

INPUT_SCHEMA = json.loads(
    (BASE / "input.schema.json").read_text()
)

OUTPUT_SCHEMA = json.loads(
    (BASE / "output.schema.json").read_text()
)

def validate_input(payload):
    jsonschema.validate(
        payload,
        INPUT_SCHEMA
    )

def validate_output(payload):
    jsonschema.validate(
        payload,
        OUTPUT_SCHEMA
    )
