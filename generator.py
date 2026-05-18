"""
Reply generation agent.

Creates professional email replies based on classified intent.
Prioritizes ChatOpenAI for natural, conversational replies.
Falls back to templates only if API is unavailable.
"""

import os
from dotenv import load_dotenv
from utils.state import EmailAgentState
from utils.knowledge_base import INSURANCE_KB
from utils.helpers import extract_name_from_email

# Load environment variables from .env file
load_dotenv()


def _template_reply(state: EmailAgentState) -> tuple[str, str, list[str]]:
    """
    Generate a professional reply using templates and knowledge base.
    
    This helper creates replies from pre-written templates that reference
    content from the knowledge base. Templates are selected based on the
    classified intent.
    
    This approach is:
      - Deterministic (same input → same output)
      - Fast (no API calls)
      - Works offline
      - Good for a demo or MVP
    
    Args:
        state: Current state with classified intent and email info
        
    Returns:
        tuple: (reply_subject, reply_body, kb_snippets_used)
               - reply_subject: Subject line for the reply
               - reply_body: Full email body
               - kb_snippets_used: List of KB keys referenced (for transparency)
    """
    
    # Extract a friendly name from the sender's email
    sender_name = extract_name_from_email(state.get("sender") or "")
    intent = state.get("intent") or "general_inquiry"
    subject_in = state.get("subject") or "Your request"
    
    # Track which KB entries we use (good for analytics/transparency)
    used: list[str] = []
    if "pricing" in INSURANCE_KB:
        used.append("pricing")
    if "term_life" in INSURANCE_KB:
        used.append("term_life")
    if "health" in INSURANCE_KB:
        used.append("health")
    
    # Get KB content for reuse in templates
    kb_pricing = INSURANCE_KB["pricing"]
    kb_life = INSURANCE_KB["term_life"]
    kb_health = INSURANCE_KB["health"]

    # Route to appropriate template based on intent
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
        # Customer asked about both pricing and coverage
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
        # Customer asking specifically about coverage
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
        # Customer asking about products in general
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
        # Fallback for general/unknown intents
        body = (
            f"Dear {sender_name},\n\n"
            "Thank you for reaching out to Nova Insurance. We have received your "
            f'message regarding "{subject_in}" and will respond with specifics shortly.\n\n'
            "If your question is urgent, please reply with your phone number and "
            "preferred time window.\n\n"
            "Kind regards,\n"
            "Nova Insurance - Customer Care"
        )

    # Construct reply subject (preserve "Re:" if already present)
    reply_subject = (
        f"Re: {subject_in}" 
        if not subject_in.lower().startswith("re:") 
        else subject_in
    )
    
    return reply_subject, body, used


def generate_reply(state: EmailAgentState) -> dict:
    """
    Node 3: Generate an automated reply.
    
    This node creates the reply email. It prioritizes ChatOpenAI for natural,
    conversational replies. Falls back to templates only if the API key is
    missing or if the API call fails.
    
    Debug logging shows:
      - Whether OPENAI_API_KEY is loaded
      - Whether ChatOpenAI is being used
      - Whether falling back to templates
      - Any API errors encountered
    
    Args:
        state: Current state with intent and email info
        
    Returns:
        dict: Updated state with reply_subject, reply_body, and kb_snippets_used
    """
    
    # Load the API key from environment (including .env file)
    openai_api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    openai_model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    
    snippets_used: list[str] = []
    
    # --- Check if OpenAI API key is available ---
    if not openai_api_key:
        print("🔵 [GENERATOR] ℹ️  OPENAI_API_KEY not found. Using template fallback.")
        reply_subject, reply_body, snippets_used = _template_reply(state)
        snippets_used.append("template_fallback_no_key")
        return {
            "reply_subject": reply_subject,
            "reply_body": reply_body,
            "kb_snippets_used": snippets_used,
        }
    
    # --- OpenAI path: Try to generate with ChatOpenAI ---
    print(f"🔵 [GENERATOR] ✅ OPENAI_API_KEY loaded. Using ChatOpenAI ({openai_model})...")
    
    try:
        from langchain_openai import ChatOpenAI
        
        # Initialize ChatOpenAI with the loaded key
        llm = ChatOpenAI(
            api_key=openai_api_key,
            model=openai_model,
            temperature=0.7,  # Higher temperature for more natural, conversational tone
        )
        
        sender_name = extract_name_from_email(state.get("sender") or "")
        intent = state.get("intent") or "general_inquiry"
        original_subject = state.get("subject") or "Your inquiry"
        normalized_body = state.get("normalized_body") or ""
        confidence = state.get("confidence") or 0.0
        
        # --- Crafted system prompt for conversational, helpful tone ---
        system_prompt = (
            "You are a helpful, friendly insurance customer support specialist. "
            "Your goal is to provide clear, conversational responses that make customers feel heard. "
            "\n\n"
            "Guidelines:\n"
            "- Be warm and personable, not robotic\n"
            "- Answer their specific question clearly and concisely\n"
            "- Provide relevant information about our products\n"
            "- Offer next steps or how they can get more help\n"
            "- Include subtle disclaimers naturally (not binding until underwriting, etc.)\n"
            "- Use short paragraphs for easy reading\n"
            "- Format: Natural email conversation, not bullet points unless listing options\n"
            "\n"
            "You're emailing a real person who needs help. Sound like a real person."
        )
        
        # --- Crafted human prompt with context and intent ---
        human_prompt = (
            f"Please write a thoughtful, conversational email reply to this customer:\n\n"
            f"---\n"
            f"CUSTOMER DETAILS:\n"
            f"Name: {sender_name}\n"
            f"Subject they emailed about: {original_subject}\n"
            f"What they said: {normalized_body}\n"
            f"\n"
            f"Their intent (what they're really asking about): {intent}\n"
            f"How confident we are about this intent: {confidence:.0%}\n"
            f"\n"
            f"PRODUCT INFORMATION WE CAN REFERENCE:\n"
            + "\n".join([f"- {k}: {v}" for k, v in INSURANCE_KB.items()])
            + f"\n---\n\n"
            f"Write a reply that:\n"
            f"1. Addresses their specific question\n"
            f"2. Sounds natural and helpful (not corporate)\n"
            f"3. Mentions relevant products or info from above if it helps\n"
            f"4. Invites them to take a next step (call, meeting, more info)\n"
            f"5. Includes a subtle legal disclaimer about underwriting\n"
            f"\n"
            f"Start with a warm greeting and end with a professional sign-off. "
            f"Keep it to 3-4 short paragraphs."
        )
        
        # --- Call ChatOpenAI ---
        print("🔵 [GENERATOR] 🤖 Calling ChatOpenAI API...")
        msg = llm.invoke(
            [
                ("system", system_prompt),
                ("human", human_prompt),
            ]
        )
        
        # Extract the generated response
        reply_body = str(msg.content).strip()
        reply_subject = f"Re: {original_subject}"
        snippets_used = ["openai_generation", "full_context_prompt"]
        
        print("🔵 [GENERATOR] ✅ ChatOpenAI response received successfully!")
        
    except ImportError:
        # LangChain OpenAI not installed
        error_msg = "langchain-openai not installed. Install with: pip install langchain-openai"
        print(f"🔵 [GENERATOR] ⚠️  Import error: {error_msg}. Using template fallback.")
        reply_subject, reply_body, snippets_used = _template_reply(state)
        snippets_used.append("template_fallback_import_error")
        
    except Exception as e:
        # API error, network error, auth error, etc.
        error_type = type(e).__name__
        error_msg = str(e)
        print(f"🔵 [GENERATOR] ⚠️  ChatOpenAI failed ({error_type}): {error_msg}")
        print(f"🔵 [GENERATOR] 🔄 Falling back to template responses...")
        
        reply_subject, reply_body, snippets_used = _template_reply(state)
        snippets_used.append(f"template_fallback_error_{error_type}")

    return {
        "reply_subject": reply_subject,
        "reply_body": reply_body,
        "kb_snippets_used": snippets_used,
    }

