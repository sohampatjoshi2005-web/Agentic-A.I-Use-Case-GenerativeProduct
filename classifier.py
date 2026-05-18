"""
Intent classification agent.

Analyzes incoming email to determine customer intent.
Uses keyword matching (simple rule-based approach suitable for demos).
In production, swap this for an LLM classifier or fine-tuned model.
"""

from utils.state import EmailAgentState
from utils.helpers import normalize_text


def classify_intent(state: EmailAgentState) -> dict:
    """
    Node 2: Classify the customer's intent from their email.
    
    This function analyzes the email body and subject line to determine
    what the customer is asking about. It uses keyword matching to score
    different intents and returns the highest-scoring one.
    
    Current intents:
      - pricing_request: Customer asking about cost
      - coverage_question: Customer asking about what's covered
      - product_details: Customer asking about product info
      - pricing_and_coverage: Combined request
      - general_inquiry: No clear intent detected
    
    Args:
        state: Current workflow state containing sender, subject, and body
        
    Returns:
        dict: Updated state with 'intent' and 'confidence' fields
        
    Tutorial tip:
        In production, replace the keyword logic here with:
        - An LLM classifier via OpenAI/Anthropic
        - A fine-tuned model trained on your company's emails
        - A rule engine with more sophisticated patterns
        
    This simple approach is beginner-friendly and works offline!
    """
    
    # Get the email text and normalize whitespace for stable matching
    text = normalize_text(state.get("normalized_body") or "").lower()
    subject = normalize_text(state.get("subject") or "").lower()

    # Track how many keyword matches we find for each intent
    scores: dict[str, float] = {
        "pricing": 0.0,
        "coverage": 0.0,
        "product_overview": 0.0,
    }

    # Define keyword sets for each intent
    # Each matching keyword adds 1.0 to the score
    pricing_terms = ("price", "pricing", "premium", "cost", "quote", "how much")
    coverage_terms = ("cover", "coverage", "what is covered", "benefit", "exclusion")
    product_terms = ("plan", "product", "policy", "term life", "health", "insurance")

    # Count matches in body and subject
    for term in pricing_terms:
        if term in text or term in subject:
            scores["pricing"] += 1.0
    
    for term in coverage_terms:
        if term in text or term in subject:
            scores["coverage"] += 1.0
    
    for term in product_terms:
        if term in text or term in subject:
            # Product terms are weighted lower since they're common
            scores["product_overview"] += 0.5

    # Special case: if both pricing AND coverage are detected, treat as combined request
    # (This is common in real customer emails and shows the workflow adapting)
    if scores["pricing"] >= 1.0 and scores["coverage"] >= 1.0:
        intent = "pricing_and_coverage"
        # Confidence increases with the strength of signals detected
        confidence = min(0.95, 0.55 + 0.1 * (scores["pricing"] + scores["coverage"]))
        return {"intent": intent, "confidence": confidence}

    # Find the intent with the highest score
    best_intent, raw_score = max(scores.items(), key=lambda kv: kv[1])

    # If no signals detected, default to general inquiry
    if raw_score <= 0:
        intent = "general_inquiry"
        confidence = 0.35
    elif best_intent == "pricing":
        intent = "pricing_request"
        confidence = min(0.95, 0.5 + 0.15 * raw_score)
    elif best_intent == "coverage":
        intent = "coverage_question"
        confidence = min(0.95, 0.5 + 0.15 * raw_score)
    else:
        intent = "product_details"
        confidence = min(0.9, 0.45 + 0.1 * raw_score)

    return {"intent": intent, "confidence": confidence}


def read_email(state: EmailAgentState) -> dict:
    """
    Node 1: Read and normalize incoming email.
    
    This is the entry point for processing a new email. It cleans up
    the raw email text and assigns a unique ID if not present.
    
    Args:
        state: Initial state containing raw sender, subject, and body
        
    Returns:
        dict: Updated state with normalized_body and message_id
    """
    import uuid
    
    # Clean up the body text for processing
    body = (state.get("body") or "").strip()
    normalized = normalize_text(body)
    
    # Generate a unique ID if not provided (useful for tracking)
    message_id = state.get("message_id") or str(uuid.uuid4())
    
    return {
        "normalized_body": normalized,
        "message_id": message_id,
    }
