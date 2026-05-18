"""
EmailAgentState definition.

This TypedDict defines the "memory" that flows through the LangGraph workflow.
Each node reads from and writes to this state.
"""

from typing import Literal, TypedDict


class EmailAgentState(TypedDict, total=False):
    """
    State carried through the LangGraph workflow.
    
    Think of this as a shared data container that passes through each step
    (read → classify → generate → send → log). Each node adds or updates fields.
    
    In production, you could extend this with:
      - Message history
      - CRM customer IDs
      - Compliance flags
      - User preferences
    """

    # --- INBOUND (incoming email data) ---
    message_id: str                  # Unique identifier for this email
    sender: str                      # Sender's email address
    subject: str                     # Email subject line
    body: str                        # Email body text

    # --- DELIVERY (where to send the reply) ---
    recipient_email: str             # Address to send the automated reply to

    # --- DERIVED (computed during workflow) ---
    normalized_body: str             # Cleaned-up body text
    intent: str                      # Classified intent (e.g., "pricing_request")
    confidence: float                # Confidence score (0.0 to 1.0)
    kb_snippets_used: list[str]      # Which KB entries were referenced

    # --- OUTBOUND (generated reply) ---
    reply_subject: str               # Reply subject line
    reply_body: str                  # Reply body text

    # --- DELIVERY STATUS ---
    send_status: Literal["sent", "failed"]  # Did the send succeed?
    send_timestamp: str              # When was it sent? (ISO 8601)
    send_error: str                  # Error message if send failed

    # --- AUDIT (for logging and analytics) ---
    logged_at: str                   # Timestamp logged
    log_path: str                    # Path to log file
