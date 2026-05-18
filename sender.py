"""
Email sending agent via Resend API.

Delivers the generated reply to the recipient using Resend's HTTPS API.
No SMTP configuration needed—just an API key!
"""

import os
import requests
from utils.state import EmailAgentState
from utils.helpers import utc_now_iso


# Resend API configuration (no SMTP needed for this demo)
RESEND_API_URL = "https://api.resend.com/emails"
RESEND_SENDER = "onboarding@resend.dev"  # Works out-of-the-box for Resend demo accounts


def send_email(state: EmailAgentState) -> dict:
    """
    Node 4: Send the generated reply via Resend API.
    
    This node posts the email to Resend's HTTPS API. No SMTP configuration
    is needed—just provide the API key in the RESEND_API_KEY environment variable.
    
    Delivery flow:
      1. Validate that we have recipient and API key
      2. Build the email payload (JSON)
      3. POST to https://api.resend.com/emails with Bearer auth
      4. Check for HTTP 2xx (success) or other status codes (failure)
      5. Return send status and any error messages
    
    Why Resend?
      - Modern HTTPS API (no legacy SMTP config)
      - Free demo account works out-of-the-box
      - Great for tutorials and MVPs
      - Production-ready when you need it
    
    Args:
        state: Current state with reply_subject, reply_body, recipient_email
        
    Returns:
        dict: Updated state with send_status, send_timestamp, send_error
    """
    
    # Extract fields from state with fallbacks
    recipient = (state.get("recipient_email") or "").strip()
    subject = (state.get("reply_subject") or "").strip()
    body = state.get("reply_body") or ""
    api_key = (os.environ.get("RESEND_API_KEY") or "").strip()

    # --- Input validation (fail early with clear messages) ---
    if not recipient:
        error_msg = "Missing recipient_email in state."
        print(f"❌ Send failed: {error_msg}")
        return {
            "send_status": "failed",
            "send_timestamp": utc_now_iso(),
            "send_error": error_msg,
        }

    if not api_key:
        error_msg = (
            "Missing RESEND_API_KEY environment variable. "
            "Set it in your shell: export RESEND_API_KEY='your_key_here'"
        )
        print(f"❌ Send failed: {error_msg}")
        return {
            "send_status": "failed",
            "send_timestamp": utc_now_iso(),
            "send_error": error_msg,
        }

    # --- Build the request ---
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    
    payload = {
        "from": RESEND_SENDER,
        "to": [recipient],
        "subject": subject,
        "text": body,
    }

    # --- Send the email ---
    try:
        response = requests.post(RESEND_API_URL, headers=headers, json=payload, timeout=30)

        # Resend returns 200/201 for success; treat any 2xx as success
        if response.ok:
            timestamp = utc_now_iso()
            print("✅ Email sent successfully!")
            print(f"   Recipient: {recipient}")
            print(f"   Status code: {response.status_code}")
            print(f"   Timestamp: {timestamp}")
            return {
                "send_status": "sent",
                "send_timestamp": timestamp,
                "send_error": "",
            }
        else:
            # API returned an error
            error_msg = f"Resend API error {response.status_code}: {response.text}"
            print(f"❌ Send failed: {error_msg}")
            return {
                "send_status": "failed",
                "send_timestamp": utc_now_iso(),
                "send_error": error_msg,
            }

    except requests.exceptions.Timeout:
        # Request timed out
        error_msg = "Resend API request timed out (30 seconds)."
        print(f"❌ Send failed: {error_msg}")
        return {
            "send_status": "failed",
            "send_timestamp": utc_now_iso(),
            "send_error": error_msg,
        }

    except requests.exceptions.RequestException as exc:
        # Network error
        error_msg = f"Network error contacting Resend API: {exc}"
        print(f"❌ Send failed: {error_msg}")
        return {
            "send_status": "failed",
            "send_timestamp": utc_now_iso(),
            "send_error": error_msg,
        }

    except Exception as exc:
        # Unexpected error
        error_msg = f"Unexpected error: {exc}"
        print(f"❌ Send failed: {error_msg}")
        return {
            "send_status": "failed",
            "send_timestamp": utc_now_iso(),
            "send_error": error_msg,
        }
