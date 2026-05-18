"""
Insurance customer-email automation agent (LangGraph) — demo-friendly for stakeholder demos.

What this script does (high level):
  1) Read / normalize an incoming message
  2) Classify the customer's intent (rules + light keyword logic — swap for an LLM call in production)
  3) Draft a professional reply using a small in-code knowledge base (+ optional OpenAI)
  4) Send the reply via Resend API (https://api.resend.com/emails) using requests
  5) Append a structured log line for audit / analytics

Environment (Resend):
  RESEND_API_KEY — Resend API key (Dashboard → API Keys); sender is fixed to
                   onboarding@resend.dev for zero-config demo use.


"""

from __future__ import annotations

import argparse
import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal, TypedDict

import requests

from langgraph.graph import END, START, StateGraph

# ---------------------------------------------------------------------------
# Presenter note: shared state is the "memory" of the graph across nodes.
# In production you might add message history, CRM ids, or compliance flags.
# ---------------------------------------------------------------------------


class EmailAgentState(TypedDict, total=False):
    """State carried through the LangGraph run."""

    # --- inbound (what you would parse from IMAP / webhook) ---
    message_id: str
    sender: str
    subject: str
    body: str

    # --- delivery: who receives the generated reply (set this in main() / API layer) ---
    recipient_email: str

    # --- derived ---
    normalized_body: str
    intent: str
    confidence: float
    kb_snippets_used: list[str]

    # --- outbound ---
    reply_subject: str
    reply_body: str
    send_status: Literal["sent", "failed"]
    send_timestamp: str
    send_error: str

    # --- audit ---
    logged_at: str
    log_path: str


# ---------------------------------------------------------------------------
# Tiny "knowledge base" — presenter: replace with vector store / documents.
# ---------------------------------------------------------------------------

INSURANCE_KB: dict[str, str] = {
    "term_life": (
        "Term Life: level premiums for the chosen term, death benefit paid to "
        "named beneficiaries, optional riders (e.g., accidental death) subject "
        "to underwriting."
    ),
    "health": (
        "Health: hospitalization and outpatient coverage per plan schedule; "
        "pre-existing conditions per policy wording; network providers for cashless."
    ),
    "pricing": (
        "Pricing depends on age, sum assured, term, health disclosures, and "
        "underwriting outcome; a personalized illustration can be shared after "
        "basic details are confirmed."
    ),
}


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_email(state: EmailAgentState) -> dict:
    """
    Node 1 — ingest: mimic parsing an incoming support email into clean fields.
    """
    body = (state.get("body") or "").strip()
    # Demo-only cleanup: collapse whitespace so downstream logic is stable.
    normalized = re.sub(r"\s+", " ", body)
    return {
        "normalized_body": normalized,
        "message_id": state.get("message_id") or str(uuid.uuid4()),
    }


def classify_intent(state: EmailAgentState) -> dict:
    """
    Node 2 — understand: map free text to a business intent.

    Tutorial tip: this is intentionally simple (keywords). In production,
    replace with an LLM classifier or a fine-tuned model, and log confidence.
    """
    text = (state.get("normalized_body") or "").lower()
    subject = (state.get("subject") or "").lower()

    scores: dict[str, float] = {
        "pricing": 0.0,
        "coverage": 0.0,
        "product_overview": 0.0,
    }

    pricing_terms = ("price", "pricing", "premium", "cost", "quote", "how much")
    coverage_terms = ("cover", "coverage", "what is covered", "benefit", "exclusion")
    product_terms = ("plan", "product", "policy", "term life", "health", "insurance")

    for t in pricing_terms:
        if t in text or t in subject:
            scores["pricing"] += 1.0
    for t in coverage_terms:
        if t in text or t in subject:
            scores["coverage"] += 1.0
    for t in product_terms:
        if t in text or t in subject:
            scores["product_overview"] += 0.5

    # If both pricing and coverage signals fire, treat as a combined request
    # (common in real customer emails — good story beat for the tutorial).
    if scores["pricing"] >= 1.0 and scores["coverage"] >= 1.0:
        intent = "pricing_and_coverage"
        confidence = min(0.95, 0.55 + 0.1 * (scores["pricing"] + scores["coverage"]))
        return {"intent": intent, "confidence": confidence}

    # Pick dominant intent with a simple tie-breaker order.
    best = max(scores.items(), key=lambda kv: kv[1])
    intent_key, raw = best

    if raw <= 0:
        intent = "general_inquiry"
        confidence = 0.35
    elif intent_key == "pricing":
        intent = "pricing_request"
        confidence = min(0.95, 0.5 + 0.15 * raw)
    elif intent_key == "coverage":
        intent = "coverage_question"
        confidence = min(0.95, 0.5 + 0.15 * raw)
    else:
        intent = "product_details"
        confidence = min(0.9, 0.45 + 0.1 * raw)

    return {"intent": intent, "confidence": confidence}


def _template_reply(state: EmailAgentState) -> tuple[str, str, list[str]]:
    """
    Business-ready baseline copy + which KB lines were used (for transparency).
    """
    sender_name = (state.get("sender") or "there").split("@", 1)[0].replace(".", " ").title()
    intent = state.get("intent") or "general_inquiry"
    subj_in = state.get("subject") or "Your request"

    used: list[str] = []
    if "pricing" in INSURANCE_KB:
        used.append("pricing")
    if "term_life" in INSURANCE_KB:
        used.append("term_life")
    if "health" in INSURANCE_KB:
        used.append("health")

    kb_pricing = INSURANCE_KB["pricing"]
    kb_life = INSURANCE_KB["term_life"]
    kb_health = INSURANCE_KB["health"]

    if intent == "pricing_request":
        body = (
            f"Dear {sender_name},\n\n"
            "Thank you for contacting us regarding pricing. "
            f"{kb_pricing}\n\n"
            "To prepare an accurate illustration, please confirm: date of birth, "
            "desired sum assured, and term. We will share a formal quote and "
            "benefit summary within one business day.\n\n"
            "Kind regards,\n"
            "Nova Insurance - Customer Care"
        )
    elif intent == "pricing_and_coverage":
        body = (
            f"Dear {sender_name},\n\n"
            "Thank you for contacting us regarding pricing and coverage. "
            f"{kb_pricing}\n\n"
            f"Regarding coverage for our term offering: {kb_life}\n\n"
            "To prepare an accurate illustration, please confirm: date of birth, "
            "desired sum assured, and term. We will share a formal quote and "
            "benefit summary within one business day.\n\n"
            "Kind regards,\n"
            "Nova Insurance - Customer Care"
        )
    elif intent == "coverage_question":
        body = (
            f"Dear {sender_name},\n\n"
            "Thank you for your question on coverage. "
            f"{kb_life}\n\n{kb_health}\n\n"
            "If you share the plan name you are considering, we can point to the "
            "exact schedule of benefits and exclusions.\n\n"
            "Kind regards,\n"
            "Nova Insurance - Customer Care"
        )
    elif intent == "product_details":
        body = (
            f"Dear {sender_name},\n\n"
            "Thank you for your interest in our insurance products. "
            f"{kb_life} {kb_health}\n\n"
            "We are happy to walk through options on a short call or share a "
            "product factsheet PDF.\n\n"
            "Kind regards,\n"
            "Nova Insurance - Customer Care"
        )
    else:
        body = (
            f"Dear {sender_name},\n\n"
            "Thank you for reaching out to Nova Insurance. We have received your "
            f"message regarding “{subj_in}” and will respond with specifics shortly.\n\n"
            "If your question is urgent, please reply with your phone number and "
            "preferred time window.\n\n"
            "Kind regards,\n"
            "Nova Insurance - Customer Care"
        )

    reply_subject = f"Re: {subj_in}" if not subj_in.lower().startswith("re:") else subj_in
    return reply_subject, body, used


def generate_reply(state: EmailAgentState) -> dict:
    """
    Node 3 — compose: create a professional reply.

    If OPENAI_API_KEY is set, we call the API for polish; otherwise we use
    templates so the demo always runs offline.
    """
    use_llm = bool(os.environ.get("OPENAI_API_KEY"))
    snippets_used: list[str]

    if use_llm:
        try:
            from langchain_openai import ChatOpenAI

            llm = ChatOpenAI(model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"), temperature=0.2)
            system = (
                "You are a concise insurance customer-care agent. "
                "Write a professional email reply. Include disclaimers: not binding "
                "until underwriting; terms apply."
            )
            human = (
                f"Sender: {state.get('sender')}\n"
                f"Subject: {state.get('subject')}\n"
                f"Body: {state.get('normalized_body')}\n"
                f"Classified intent: {state.get('intent')} (confidence {state.get('confidence')})\n"
                f"Reference facts: {INSURANCE_KB}"
            )
            msg = llm.invoke(
                [
                    ("system", system),
                    ("human", human),
                ]
            )
            reply_body = str(msg.content).strip()
            reply_subject = f"Re: {state.get('subject') or 'Your inquiry'}"
            snippets_used = ["openai_generation", "kb_in_prompt"]
        except Exception:
            # Demo resilience: never fail the tutorial if the network/model errors.
            reply_subject, reply_body, snippets_used = _template_reply(state)
    else:
        reply_subject, reply_body, snippets_used = _template_reply(state)

    return {
        "reply_subject": reply_subject,
        "reply_body": reply_body,
        "kb_snippets_used": snippets_used,
    }


# Resend delivery constants — no SMTP config needed.
RESEND_API_URL = "https://api.resend.com/emails"
RESEND_SENDER  = "onboarding@resend.dev"   # works out-of-the-box for demos


def send_email(state: EmailAgentState) -> dict:
    """
    Node 4 — deliver: send the generated reply via the Resend API over HTTPS.

    Delivery flow:
      1. Read RESEND_API_KEY from environment.
      2. POST JSON payload to https://api.resend.com/emails with Bearer auth.
      3. Treat HTTP 2xx as success; surface status code + body on any failure.

    Inputs (from state):
      recipient_email — who receives the message
      reply_subject   — subject line
      reply_body      — plain-text body

    Auth (environment):
      RESEND_API_KEY — API key from the Resend dashboard (Dashboard → API Keys)

    Sender is fixed to onboarding@resend.dev so the demo works with a free
    Resend account and no custom domain setup required.

    Returns send_status \"sent\" or \"failed\" for downstream logging and dashboards.
    """
    recipient = (state.get("recipient_email") or "").strip()
    subject   = (state.get("reply_subject")   or "").strip()
    body      = state.get("reply_body") or ""
    api_key   = (os.environ.get("RESEND_API_KEY") or "").strip()

    # --- Input validation (fail fast with clear demo messages) ---------------
    if not recipient:
        err = "Missing recipient_email in state."
        print(f"Send failed: {err}")
        return {"send_status": "failed", "send_timestamp": _utc_now_iso(), "send_error": err}

    if not api_key:
        err = "Missing RESEND_API_KEY environment variable (set it in your shell or .env)."
        print(f"Send failed: {err}")
        return {"send_status": "failed", "send_timestamp": _utc_now_iso(), "send_error": err}

    # --- Build and POST the request ------------------------------------------
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "from":    RESEND_SENDER,
        "to":      [recipient],
        "subject": subject,
        "text":    body,
    }

    try:
        response = requests.post(RESEND_API_URL, headers=headers, json=payload, timeout=30)

        # Resend returns 200 / 201 on success; treat any 2xx as sent.
        if response.ok:
            ts = _utc_now_iso()
            print("email sent successfully")
            print(f"recipient email: {recipient}")
            print(f"timestamp: {ts}")
            print(f"resend status code: {response.status_code}")
            return {"send_status": "sent", "send_timestamp": ts, "send_error": ""}
        else:
            err = f"Resend API error {response.status_code}: {response.text}"
            print(f"Send failed: {err}")
            return {"send_status": "failed", "send_timestamp": _utc_now_iso(), "send_error": err}

    except requests.exceptions.Timeout:
        err = "Resend API request timed out (30 s)."
        print(f"Send failed: {err}")
        return {"send_status": "failed", "send_timestamp": _utc_now_iso(), "send_error": err}

    except requests.exceptions.RequestException as exc:
        err = f"Network error contacting Resend API: {exc}"
        print(f"Send failed: {err}")
        return {"send_status": "failed", "send_timestamp": _utc_now_iso(), "send_error": err}

    except Exception as exc:
        err = f"Unexpected error: {exc}"
        print(f"Send failed: {err}")
        return {"send_status": "failed", "send_timestamp": _utc_now_iso(), "send_error": err}


def log_response(state: EmailAgentState) -> dict:
    """
    Node 5 — audit: persist a JSON line for CRM / analytics pipelines.
    """
    log_path = Path(__file__).resolve().parent / "email_automation_log.jsonl"
    record = {
        "logged_at": _utc_now_iso(),
        "message_id": state.get("message_id"),
        "sender": state.get("sender"),
        "recipient_email": state.get("recipient_email"),
        "intent": state.get("intent"),
        "confidence": state.get("confidence"),
        "send_status": state.get("send_status"),
        "send_timestamp": state.get("send_timestamp"),
        "send_error": state.get("send_error"),
        "reply_subject": state.get("reply_subject"),
        "reply_body": state.get("reply_body"),
        "kb_snippets_used": state.get("kb_snippets_used"),
    }
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    return {"logged_at": record["logged_at"], "log_path": str(log_path)}


def build_graph():
    """
    Wire nodes linearly: matches the whiteboard flow for the 5-minute story.
    START → read → classify → generate → send_email → log → END
    """
    g = StateGraph(EmailAgentState)
    g.add_node("read_email", read_email)
    g.add_node("classify_intent", classify_intent)
    g.add_node("generate_reply", generate_reply)
    g.add_node("send_email", send_email)
    g.add_node("log_response", log_response)

    g.add_edge(START, "read_email")
    g.add_edge("read_email", "classify_intent")
    g.add_edge("classify_intent", "generate_reply")
    g.add_edge("generate_reply", "send_email")
    g.add_edge("send_email", "log_response")
    g.add_edge("log_response", END)

    return g.compile()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the LangGraph insurance email agent and send the reply via Resend API."
    )
    parser.add_argument(
        "--to",
        "-t",
        dest="recipient",
        required=True,
        metavar="EMAIL",
        help="Real recipient address for the generated reply (required for immediate testing).",
    )
    args = parser.parse_args()

    graph = build_graph()

    # --- Sample inbound email (swap this dict for webhook / IMAP payload in prod) ---
    initial: EmailAgentState = {
        "sender": "jane.customer@example.com",
        "subject": "Question about pricing and coverage for your term plan",
        "body": (
            "Hi,\n\n"
            "I need the pricing details for the insurance plan and what is covered "
            "under the term product. Please email me a brochure.\n\n"
            "Thanks,\nJane"
        ),
        # Deliver the automated reply to your chosen inbox (CLI override).
        "recipient_email": args.recipient.strip(),
    }

    print("Running LangGraph email automation agent...\n")
    final_state = graph.invoke(initial)

    print("\n--- Final state (key fields) ---")
    print(f"intent:           {final_state.get('intent')}")
    print(f"confidence:       {final_state.get('confidence')}")
    print(f"send_status:      {final_state.get('send_status')}")
    print(f"recipient:        {final_state.get('recipient_email')}")
    if final_state.get("send_error"):
        print(f"send_error:       {final_state.get('send_error')}")
    print(f"log file:         {final_state.get('log_path')}")


if __name__ == "__main__":
    main()
