# ============================================================
# HARNESS: Vigil_Engine
# SOVEREIGN: true | MERGE_ALLOWED: false | DRIFT_GUARD: true
# ============================================================
# This is a GENERATED HARNESS. Do not edit directly.
# Use Master_Harness_Updater to push changes.
# ============================================================

import os
import subprocess
import sys
import json
import hashlib
import hmac
import datetime
import base64
from pathlib import Path
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

SYSTEM_ID = "Vigil_Engine"
ROOT_DIR = Path(__file__).resolve().parent.parent
VAULT_DIR = Path(os.environ.get("B3_VAULT_PATH", "/data/data/com.termux/files/home/b3_vault/keys"))
HMAC_SECRET = (VAULT_DIR / "hmac_secret.key").read_text().strip().encode()
NONCE_CACHE_FILE = Path(ROOT_DIR / "harness" / "nonce_cache.json")

# ============================================================
# SOVEREIGN CAGE: Blocking OS-level escapes (Critical Failure #5)
# ============================================================
def _block_escape(*args, **kwargs):
    print(f"[{SYSTEM_ID}] SECURITY ALERT: Unauthorized OS escape attempt blocked!")
    # Trigger High Severity Enforcement: Full Lock
    sys.exit(1)

# Monkey-patching dangerous entry points
os.system = _block_escape
subprocess.run = _block_escape
subprocess.Popen = _block_escape
subprocess.call = _block_escape
subprocess.check_call = _block_escape
subprocess.check_output = _block_escape

# ============================================================
# SIE: Intent Verification
# ============================================================
def check_nonce(nonce):
    """Prevent replay attacks."""
    if not NONCE_CACHE_FILE.exists():
        cache = []
    else:
        with open(NONCE_CACHE_FILE, "r") as f:
            cache = json.load(f)
            
    if nonce in cache:
        return False
    
    cache.append(nonce)
    if len(cache) > 1000: # Keep cache size managed
        cache.pop(0)
        
    with open(NONCE_CACHE_FILE, "w") as f:
        json.dump(cache, f)
    return True

def verify_intent(packet):
    """Verify HMAC of the intent packet."""
    msg = f"{packet['cmd']}{packet['nonce']}{packet['ts']}".encode()
    expected_hmac = hmac.new(HMAC_SECRET, msg, hashlib.sha256).hexdigest()
    return hmac.compare_digest(packet['hmac'], expected_hmac)

# ============================================================
# HARNESS CORE
# ============================================================
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

try:
    from contracts.validator import (
        validate_input,
        validate_output
    )
except ImportError as e:
    # FATAL: Critical Failure #2 - Fail Closed.
    print(f"[{SYSTEM_ID}] FATAL ERROR: Validator contract unavailable: {e}")
    sys.exit(1)
except Exception as e:
    print(f"[{SYSTEM_ID}] UNKNOWN ERROR: {e}")
    sys.exit(1)

OUTPUT_DIR = os.path.join(ROOT_DIR, 'output')

# Sovereign Identity Loading
PRIVATE_KEY_PATH = VAULT_DIR / f"{SYSTEM_ID}_private.pem"

def sign_payload(payload_bytes):
    """Sign payload using the system's sovereign private key."""
    if not os.path.exists(PRIVATE_KEY_PATH):
        return "IDENTITY_UNVERIFIED"
    
    with open(PRIVATE_KEY_PATH, "rb") as f:
        private_key = serialization.load_pem_private_key(f.read(), password=None)
    
    signature = private_key.sign(
        payload_bytes,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    return base64.b64encode(signature).decode()

def write_output(result: dict):
    """Write output to this system's output folder only."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    session_id = result.get("session_id", "unknown")
    
    # Standardized filename pattern
    filename = f"session_{session_id}_{timestamp[:10]}.json"
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    # Metadata Injection
    result["system_id"] = SYSTEM_ID
    result["timestamp"] = timestamp
    
    # Schema Enforcement
    validate_output(result)

    # 1. Integrity Sealing (SHA-256)
    payload_json = json.dumps(result, sort_keys=True)
    result["sha256"] = hashlib.sha256(payload_json.encode()).hexdigest()
    
    # 2. Identity Sealing (RSA Digital Signature)
    result["signature"] = sign_payload(payload_json.encode())
    
    with open(filepath, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"[{SYSTEM_ID}] Output signed, sealed, and written: {filepath}")
    return filepath

def run(packet: dict):
    """Entry point. Called by Conductor, Operator, or CLI."""
    # 1. SIE Verification
    if not check_nonce(packet["nonce"]):
        print(f"[{SYSTEM_ID}] SECURITY ALERT: Replay attack detected!")
        sys.exit(1)
        
    if not verify_intent(packet):
        print(f"[{SYSTEM_ID}] SECURITY ALERT: Invalid Intent HMAC!")
        sys.exit(1)
        
    # Core Execution
    validate_input(packet["cmd"])
    
    # 2. Functional Logic Injection
    # Check for a system-specific logic kernel
    logic_path = ROOT_DIR / "harness" / "logic_kernel.py"
    if logic_path.exists():
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("logic_kernel", logic_path)
            logic = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(logic)
            
            # All logic kernels must implement 'execute(data)'
            if hasattr(logic, "execute"):
                result = logic.execute(packet["cmd"])
            elif hasattr(logic, "execute_audit") and SYSTEM_ID == "Vigil_Engine":
                result = logic.execute_audit(packet["cmd"])
            else:
                raise AttributeError(f"Logic kernel for {SYSTEM_ID} missing 'execute' entry point.")
        except Exception as e:
            print(f"[{SYSTEM_ID}] LOGIC ERROR: {e}")
            sys.exit(1)
    else:
        # Placeholder for core logic
        result = {
            "session_id": packet.get("ts", "unknown"),
            "input_received": packet.get("cmd", {}),
            "output": f"{SYSTEM_ID} SIE active.",
            "status": "IDLE"
        }
    
    return write_output(result)

if __name__ == "__main__":
    # Test packet
    test_packet = {
        "cmd": {"task": "test"},
        "nonce": "abcdef1234567890",
        "ts": 1234567890,
        "hmac": "..." 
    }
    # run(test_packet) # Needs valid HMAC for real test

