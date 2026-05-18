"""
LangGraph workflow definition.

This module constructs the email automation workflow graph that orchestrates
the flow of data through each processing step.
"""

from langgraph.graph import END, START, StateGraph
from utils.state import EmailAgentState
from agents.classifier import read_email, classify_intent
from agents.generator import generate_reply
from agents.sender import send_email
from agents.logger import log_response


def build_graph():
    """
    Build the LangGraph workflow.
    
    This function constructs the directed graph that defines the workflow:
    
    START
      ↓
    read_email        (Node 1: Normalize and ingest)
      ↓
    classify_intent   (Node 2: Understand customer intent)
      ↓
    generate_reply    (Node 3: Compose professional reply)
      ↓
    send_email        (Node 4: Deliver via Resend API)
      ↓
    log_response      (Node 5: Persist record for audit)
      ↓
    END
    
    Linear flow: Each step depends on the previous one.
    In production, you could add:
      - Conditional edges (e.g., different paths for different intents)
      - Loops (e.g., retry on failure)
      - Parallel branches (e.g., log and send concurrently)
    
    Returns:
        A compiled LangGraph StateGraph ready to invoke.
        
    Example:
        >>> graph = build_graph()
        >>> result = graph.invoke(initial_state)
    """
    
    # Create the state graph with EmailAgentState as the schema
    g = StateGraph(EmailAgentState)
    
    # --- Add nodes (functions to execute) ---
    g.add_node("read_email", read_email)
    g.add_node("classify_intent", classify_intent)
    g.add_node("generate_reply", generate_reply)
    g.add_node("send_email", send_email)
    g.add_node("log_response", log_response)

    # --- Add edges (workflow transitions) ---
    # Start → read
    g.add_edge(START, "read_email")
    
    # Linear pipeline
    g.add_edge("read_email", "classify_intent")
    g.add_edge("classify_intent", "generate_reply")
    g.add_edge("generate_reply", "send_email")
    g.add_edge("send_email", "log_response")
    
    # End
    g.add_edge("log_response", END)

    # Compile the graph for execution
    return g.compile()
