"""
Logging and audit agent.

Persists email processing records to a JSON log file for CRM/analytics pipelines.
"""

import json
from pathlib import Path
from utils.state import EmailAgentState
from utils.helpers import utc_now_iso


def log_response(state: EmailAgentState) -> dict:
    """
    Node 5: Log the email processing result.
    
    This node records a JSON line containing:
      - Who sent the email and who it was sent to
      - What intent was classified and the confidence score
      - Whether sending succeeded, and when
      - What reply was generated
      - Which KB snippets were used
    
    The log is stored in a .jsonl file (JSON Lines format), which is great for:
      - Analytics: Track intent distribution, success rates
      - Compliance: Audit trail of what was sent and when
      - Debugging: Review what happened for specific emails
      - Machine learning: Use logs to train better classifiers
    
    Log file location:
      The log is written to 'logs/email_automation_log.jsonl' relative to this script.
    
    Args:
        state: Final state after all processing
        
    Returns:
        dict: Updated state with logged_at and log_path
    """
    
    # Determine the log file path
    # Use 'logs/' directory at project root
    log_dir = Path(__file__).resolve().parent.parent / "logs"
    log_dir.mkdir(exist_ok=True)  # Create if doesn't exist
    log_path = log_dir / "email_automation_log.jsonl"
    
    # Build a complete record of this email processing
    record = {
        # --- Audit timestamp ---
        "logged_at": utc_now_iso(),
        
        # --- Input (who sent it) ---
        "message_id": state.get("message_id"),
        "sender": state.get("sender"),
        
        # --- Output destination ---
        "recipient_email": state.get("recipient_email"),
        
        # --- Classification ---
        "intent": state.get("intent"),
        "confidence": state.get("confidence"),
        
        # --- Delivery result ---
        "send_status": state.get("send_status"),
        "send_timestamp": state.get("send_timestamp"),
        "send_error": state.get("send_error"),
        
        # --- Generated content ---
        "reply_subject": state.get("reply_subject"),
        "reply_body": state.get("reply_body"),
        
        # --- Analytics ---
        "kb_snippets_used": state.get("kb_snippets_used"),
    }
    
    # Append as a JSON line (one record per line)
    # Using .jsonl format allows easy streaming/processing of logs
    try:
        with log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        
        print(f"📝 Logged to {log_path}")
        
    except Exception as e:
        print(f"⚠️  Warning: Could not write log file: {e}")
    
    # Return the logging details for the final state
    return {
        "logged_at": record["logged_at"],
        "log_path": str(log_path),
    }
