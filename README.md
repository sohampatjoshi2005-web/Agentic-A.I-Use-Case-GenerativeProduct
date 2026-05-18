# LangGraph Email Automation Agent - Modular Edition

A beginner-friendly, modular email automation system for insurance customer support. Uses LangGraph for workflow orchestration and Resend API for email delivery.

## 🎯 What It Does

The agent automates customer email responses by:

1. **Reading** — Normalizes incoming email text
2. **Classifying** — Determines customer intent (pricing, coverage, product info, etc.)
3. **Generating** — Creates a professional reply using templates or LLM
4. **Sending** — Delivers via Resend API (no SMTP needed)
5. **Logging** — Records transaction for audit and analytics

## 📁 Project Structure

```
langgraph-email-agent-demo/
│
├── app.py                    # Main entry point
├── graph.py                  # LangGraph workflow definition
├── requirements.txt          # Python dependencies
│
├── agents/                   # Individual processing agents
│   ├── __init__.py
│   ├── classifier.py         # Intent classification node
│   ├── generator.py          # Reply generation node
│   ├── sender.py             # Email delivery node (Resend API)
│   └── logger.py             # Audit logging node
│
├── utils/                    # Shared utilities
│   ├── __init__.py
│   ├── state.py              # EmailAgentState definition
│   ├── knowledge_base.py     # Insurance KB content
│   └── helpers.py            # Common utility functions
│
└── logs/                     # Output directory for audit logs
    └── email_automation_log.jsonl
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Resend API Key

Get a free API key at [resend.com](https://resend.com):

```bash
# macOS/Linux
export RESEND_API_KEY="your_api_key_here"

# Windows (PowerShell)
$env:RESEND_API_KEY="your_api_key_here"
```

### 3. Run the Agent

```bash
python app.py --to recipient@example.com
```

Example:
```bash
python app.py --to my-inbox@gmail.com
```

### 4. Check the Logs

The agent writes structured JSON logs to `logs/email_automation_log.jsonl`. Each line is a complete record of one email processing:

```bash
cat logs/email_automation_log.jsonl | jq .
```

## 🔧 Optional: Use OpenAI for Better Replies

By default, the agent uses pre-written templates (works offline). For more natural replies powered by LLM:

```bash
export OPENAI_API_KEY="sk-..."
export OPENAI_MODEL="gpt-4o-mini"  # Optional
python app.py --to recipient@example.com
```

If OpenAI is unavailable, the agent gracefully falls back to templates.

## 📚 Module Guide

### `agents/classifier.py`

Analyzes customer intent using keyword matching. Currently recognizes:

- **pricing_request** — "How much?" / "What's the cost?"
- **coverage_question** — "What's covered?" / "What are exclusions?"
- **product_details** — General product questions
- **pricing_and_coverage** — Combined request
- **general_inquiry** — Unknown intent

**Beginner tip:** Replace the keyword logic with an LLM call for production accuracy.

```python
def classify_intent(state: EmailAgentState) -> dict:
    # Keywords are case-insensitive and scored
    # Highest-scoring intent wins
    ...
```

### `agents/generator.py`

Creates professional replies. Two modes:

1. **Template mode** (default) — Fast, deterministic, offline
2. **LLM mode** (with OPENAI_API_KEY) — More natural, context-aware

Both reference the knowledge base in `utils/knowledge_base.py`.

### `agents/sender.py`

Sends email via Resend API. Handles:

- Input validation (recipient, API key)
- HTTP requests to Resend
- Error handling (timeouts, network issues)
- Result logging

No SMTP configuration needed!

### `agents/logger.py`

Persists structured JSON logs. One line per email, containing:

- Timestamp and message ID
- Sender and recipient
- Classified intent and confidence
- Send status and any errors
- Generated reply subject/body
- KB snippets used

Perfect for analytics, compliance audits, and debugging.

### `utils/state.py`

Defines `EmailAgentState` — the "memory" of the workflow. Every node reads from and writes to this state. Think of it like a shared data structure passed through a pipeline.

### `utils/knowledge_base.py`

A simple in-memory KB with insurance facts:

- `term_life` — Term life insurance info
- `health` — Health insurance info
- `pricing` — General pricing info

**For production:** Replace with a vector database (Pinecone, Weaviate) or RAG system.

### `utils/helpers.py`

Common utilities:

- `utc_now_iso()` — ISO 8601 timestamps
- `normalize_text()` — Clean whitespace
- `extract_name_from_email()` — Parse "jane.smith@example.com" → "Jane Smith"

### `graph.py`

Orchestrates the workflow using LangGraph:

```
START → read_email → classify_intent → generate_reply → send_email → log_response → END
```

Linear flow (each step depends on the previous). You could add:

- **Conditional edges:** Different paths for different intents
- **Loops:** Retry on failure
- **Parallel branches:** Send and log concurrently

## 🧪 Testing

### Test with a Real Email

```bash
export RESEND_API_KEY="re_abc123"
python app.py --to me@example.com
```

Check your inbox for the reply!

### Test with Different Intents

Edit the sample email in `app.py` to test different scenarios:

```python
# Test pricing request
initial_state: EmailAgentState = {
    "sender": "john@example.com",
    "subject": "How much do your plans cost?",
    "body": "What are the pricing options?",
    "recipient_email": args.recipient.strip(),
}
```

## 📊 Understanding the Output

The script prints:

1. **Processing results** — Intent, confidence, delivery status
2. **Generated reply** — Full email sent to recipient
3. **Log location** — Where the record was persisted

Log file example (`email_automation_log.jsonl`):

```json
{
  "logged_at": "2026-05-12T14:30:45Z",
  "message_id": "uuid-here",
  "sender": "jane@example.com",
  "recipient_email": "me@example.com",
  "intent": "pricing_and_coverage",
  "confidence": 0.75,
  "send_status": "sent",
  "send_timestamp": "2026-05-12T14:30:44Z",
  "send_error": "",
  "reply_subject": "Re: Question about pricing and coverage",
  "reply_body": "Dear Jane, ...",
  "kb_snippets_used": ["pricing", "term_life", "health"]
}
```

## 🔄 Extending the Agent

### Add a New Node

1. Create a function in `agents/`:

```python
# agents/my_agent.py
def my_processing_step(state: EmailAgentState) -> dict:
    """Your step here."""
    return {"new_field": "value"}
```

2. Add to graph in `graph.py`:

```python
g.add_node("my_step", my_processing_step)
g.add_edge("previous_step", "my_step")
g.add_edge("my_step", "next_step")
```

### Replace the Classifier

Swap keyword matching for an LLM:

```python
# agents/classifier.py
def classify_intent(state: EmailAgentState) -> dict:
    from langchain_openai import ChatOpenAI
    
    llm = ChatOpenAI()
    # Use LLM instead of keywords
    ...
```

### Use a Vector DB for KB

Replace `INSURANCE_KB` in `utils/knowledge_base.py`:

```python
from pinecone import Pinecone

kb = Pinecone()
results = kb.query(state.get("normalized_body"), top_k=3)
```

## 🐛 Troubleshooting

### "Missing RESEND_API_KEY"

```bash
export RESEND_API_KEY="your_key_here"
python app.py --to recipient@example.com
```

### "Send failed: Network error"

Check your internet connection and API key. See the full error in the output.

### "ModuleNotFoundError: No module named 'utils'"

Run `python app.py` from the project root directory.

### Logs not appearing

Check `logs/email_automation_log.jsonl`. Ensure the `logs/` directory exists and is writable.

## 📖 Code Comments

All files are thoroughly commented for beginners. Look for:

- **Module docstrings** — What does this file do?
- **Function docstrings** — What does this function do and return?
- **Inline comments** — Why is this code doing this?
- **"Tutorial tip" markers** — Where to extend for production

## 🎓 Learning Path

1. Start with `app.py` — Understand the entry point
2. Explore `graph.py` — See how nodes connect
3. Read `agents/` — Understand each processing step
4. Check `utils/` — Common utilities
5. Modify `initial_state` in `app.py` to test different emails
6. Add custom intents to the classifier
7. Extend with a vector DB for KB

## 📝 License

Demo code for learning and prototyping.

## 💡 Key Takeaways

✅ **Modular** — Each agent is independent and testable  
✅ **Beginner-friendly** — Well-commented, clear structure  
✅ **Production-ready foundation** — Easily extendable  
✅ **Works offline** — Templates + no LLM = no API required  
✅ **Audit trail** — Complete JSON logs for compliance  

Happy learning! 🚀
