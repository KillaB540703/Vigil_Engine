# ============================================================
# HARNESS: Vigil_Engine
# SOVEREIGN: true | MERGE_ALLOWED: false | DRIFT_GUARD: true
# This harness enforces system boundary.
# It reads input, validates schema, runs core, writes output.
# It NEVER writes to another system's output folder.
# ============================================================

import json
import hashlib
import datetime
import os
from pathlib import Path
import sys

# Add the system root to sys.path so we can import 'contracts'
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from contracts.validator import (
    validate_input,
    validate_output
)

SYSTEM_ID = "Vigil_Engine"
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'output')

def validate_input(payload: dict) -> bool:
    """Enforce that input has minimum required fields."""
    required = ["session_id", "input_data"]
    return all(k in payload for k in required)

def write_output(result: dict):
    """Write output to this system's output folder only."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    session_id = result.get("session_id", "unknown")
    filename = f"session_{session_id}_{timestamp[:10]}.json"
    filepath = os.path.join(OUTPUT_DIR, filename)
    result["system_id"] = SYSTEM_ID
    result["timestamp"] = timestamp
    validate_output(result)

    result["sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True).encode()
    ).hexdigest()
    with open(filepath, 'w') as f:
        json.dump(result, f, indent=2)
    print(f"[{SYSTEM_ID}] Output written: {filepath}")
    return filepath

def run(payload: dict):
    """Entry point. Called by Conductor or CLI."""
    validate_input(payload)
    # Core logic placeholder — replace with system-specific logic
    result = {
        "session_id": payload["session_id"],
        "input_received": payload["input_data"],
        "output": f"{SYSTEM_ID} processed successfully.",
        "status": "OK"
    }
    return write_output(result)

if __name__ == "__main__":
    # Test run
    test_payload = {
        "session_id": "test_001",
        "input_data": "Scaffold test input"
    }
    run(test_payload)
