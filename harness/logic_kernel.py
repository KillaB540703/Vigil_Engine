import os
import json
from pathlib import Path

# Vigil_Engine Logic Kernel: The Audit Sentinel
# This file is injected into Vigil_Engine/harness/logic.py (simulated)
# or replaces the placeholder in harness.py

def execute(packet_cmd):
    """
    Performs a Sovereign Audit on incoming system intents.
    Verifies classification and justification lengths.
    """
    task_data = packet_cmd.get("input_data", {})
    findings = []
    
    # 1. Classification Audit
    classification = task_data.get("classification", "UNKNOWN")
    if classification not in ["INTERNAL", "SENSITIVE", "RESTRICTED", "EMERGENCY"]:
        findings.append(f"INVALID_CLASSIFICATION: {classification}")
    
    # 2. Justification Audit
    justification = task_data.get("justification", "")
    if len(justification) < 15:
        findings.append("INSUFFICIENT_JUSTIFICATION_LENGTH")
        
    # 3. Decision
    status = "VERIFIED" if not findings else "AUDIT_FLAGGED"
    
    return {
        "session_id": packet_cmd.get("session_id", "unknown"),
        "status": status,
        "audit_findings": findings,
        "engine_metadata": {
            "name": "Vigil_Engine_Sentinel",
            "version": "1.0.1",
            "mode": "ACTIVE_GOVERNANCE"
        }
    }
