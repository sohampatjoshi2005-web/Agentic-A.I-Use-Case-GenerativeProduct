"""
Email Automation Agent - Premium Streamlit Frontend.

A modern, animated web dashboard for the LangGraph email automation workflow.
Professional design suitable for webinars and enterprise demonstrations.

Features:
  - Animated hero header with AI status
  - Premium card styling with gradients and shadows
  - Smooth progress tracking with spinners
  - Professional email client preview
  - Real-time statistics and metrics
  - Confidence meters and status indicators
  - Execution history with timing

Run: streamlit run app.py
"""

import streamlit as st
import json
import time
from datetime import datetime
from pathlib import Path
from graph import build_graph
from utils.state import EmailAgentState
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- Streamlit Configuration ---
st.set_page_config(
    page_title="AI Email Automation",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Premium CSS Styling
st.markdown("""
    <style>
    /* Root Variables */
    :root {
        --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        --success-gradient: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        --warning-gradient: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        --dark-bg: #0f172a;
        --card-shadow: 0 10px 40px rgba(0, 0, 0, 0.08);
        --card-shadow-hover: 0 15px 50px rgba(0, 0, 0, 0.12);
    }
    
    /* Main Container */
    .main {
        background: linear-gradient(180deg, #f5f7fa 0%, #ffffff 100%);
        padding: 0 !important;
    }
    
    /* Hero Section - Premium Design */
    .hero-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 4rem 3rem;
        margin: -1rem -1rem 2rem -1rem;
        color: white;
        box-shadow: 0 15px 50px rgba(102, 126, 234, 0.25);
        position: relative;
        overflow: hidden;
    }
    
    .hero-container::before {
        content: '';
        position: absolute;
        top: -30%;
        right: -15%;
        width: 600px;
        height: 600px;
        background: radial-gradient(circle, rgba(255, 255, 255, 0.15) 0%, rgba(255, 255, 255, 0) 70%);
        border-radius: 50%;
        animation: float 6s ease-in-out infinite;
    }
    
    .hero-container::after {
        content: '';
        position: absolute;
        bottom: -20%;
        left: -10%;
        width: 400px;
        height: 400px;
        background: radial-gradient(circle, rgba(255, 255, 255, 0.1) 0%, rgba(255, 255, 255, 0) 70%);
        border-radius: 50%;
        animation: float 8s ease-in-out infinite reverse;
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-20px); }
    }
    
    .hero-content {
        position: relative;
        z-index: 2;
    }
    
    .hero-title {
        font-size: 3.2rem;
        font-weight: 900;
        margin: 0 0 0.5rem 0;
        letter-spacing: -1px;
        line-height: 1.1;
    }
    
    .hero-subtitle {
        font-size: 1.15rem;
        opacity: 0.9;
        margin-bottom: 1.5rem;
        font-weight: 300;
        letter-spacing: 0.5px;
    }
    
    .hero-status {
        display: inline-flex;
        align-items: center;
        background: rgba(255, 255, 255, 0.25);
        padding: 0.7rem 1.3rem;
        border-radius: 50px;
        font-size: 0.95rem;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.4);
        font-weight: 600;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
        transition: all 0.3s ease;
    }
    
    .hero-status:hover {
        background: rgba(255, 255, 255, 0.35);
        transform: translateY(-2px);
    }
    
    .status-dot {
        width: 10px;
        height: 10px;
        background: #38ef7d;
        border-radius: 50%;
        margin-right: 0.7rem;
        animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
        box-shadow: 0 0 10px rgba(56, 239, 125, 0.6);
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; box-shadow: 0 0 10px rgba(56, 239, 125, 0.6); }
        50% { opacity: 0.7; box-shadow: 0 0 20px rgba(56, 239, 125, 0.8); }
    }
    
    /* Premium Cards */
    .premium-card {
        background: white;
        border-radius: 1.2rem;
        padding: 2.2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.06);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        border: 1px solid rgba(102, 126, 234, 0.08);
    }
    
    .premium-card:hover {
        box-shadow: 0 12px 48px rgba(102, 126, 234, 0.12);
        transform: translateY(-4px);
        border-color: rgba(102, 126, 234, 0.15);
    }
    
    /* Gradient Cards */
    .gradient-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 1.2rem;
        padding: 2.2rem;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 12px 40px rgba(102, 126, 234, 0.25);
        transition: all 0.4s ease;
        border: 1px solid rgba(255, 255, 255, 0.15);
    }
    
    .gradient-card:hover {
        box-shadow: 0 16px 50px rgba(102, 126, 234, 0.35);
        transform: translateY(-4px);
    }
    
    .success-card {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        border-radius: 1.2rem;
        padding: 1.8rem;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 35px rgba(17, 153, 142, 0.25);
        border: 1px solid rgba(255, 255, 255, 0.15);
        font-weight: 600;
    }
    
    .error-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        border-radius: 1.2rem;
        padding: 1.8rem;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 35px rgba(245, 87, 108, 0.25);
        border: 1px solid rgba(255, 255, 255, 0.15);
        font-weight: 600;
    }
    
    .demo-info-card {
        background: linear-gradient(135deg, #ffa500 0%, #ff6b6b 100%);
        border-radius: 1.2rem;
        padding: 1.5rem;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 35px rgba(255, 107, 107, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.15);
        font-size: 0.95rem;
    }
    
    /* Workflow Step Cards */
    .step-card {
        text-align: center;
        padding: 1.8rem 1rem;
        border-radius: 1.2rem;
        font-weight: 700;
        margin: 0.5rem;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        border: 2px solid #e9ecef;
        background: white;
        position: relative;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
    }
    
    .step-card.active {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-color: #667eea;
        box-shadow: 0 12px 35px rgba(102, 126, 234, 0.3);
        animation: slideIn 0.4s ease;
    }
    
    .step-card.completed {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
        border-color: #11998e;
        box-shadow: 0 10px 30px rgba(17, 153, 142, 0.2);
    }
    
    .step-card.pending {
        background: white;
        color: #9ca3af;
        border-color: #e5e7eb;
    }
    
    @keyframes slideIn {
        from { transform: scale(0.95); opacity: 0; }
        to { transform: scale(1); opacity: 1; }
    }
    
    .step-icon {
        font-size: 2.5rem;
        margin-bottom: 0.5rem;
        display: block;
        line-height: 1;
    }
    
    .step-label {
        font-size: 0.95rem;
        display: block;
        margin-bottom: 0.5rem;
        font-weight: 700;
    }
    
    .step-status {
        font-size: 0.8rem;
        opacity: 0.85;
        display: block;
        font-weight: 500;
    }
    
    /* Intent Badge */
    .intent-badge {
        display: inline-block;
        padding: 1rem 2rem;
        border-radius: 50px;
        font-weight: 800;
        font-size: 1.2rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.35);
        margin: 1.2rem 0;
        letter-spacing: 0.5px;
    }
    
    /* Confidence Meter */
    .confidence-container {
        margin: 2rem 0;
        padding: 1.5rem 0;
        border-top: 2px solid #f0f0f0;
        border-bottom: 2px solid #f0f0f0;
    }
    
    .confidence-label {
        display: flex;
        justify-content: space-between;
        margin-bottom: 1rem;
        font-weight: 700;
        color: #1a1a1a;
        font-size: 1rem;
    }
    
    .confidence-bar {
        width: 100%;
        height: 14px;
        background: #e5e7eb;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.08);
    }
    
    .confidence-fill {
        height: 100%;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        border-radius: 12px;
        transition: width 0.5s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* Email Preview - Professional Client Style */
    .email-preview {
        background: white;
        border-radius: 1.2rem;
        overflow: hidden;
        box-shadow: 0 12px 45px rgba(0, 0, 0, 0.1);
        margin: 1.5rem 0;
        border: 1px solid #e5e7eb;
        transition: all 0.3s ease;
    }
    
    .email-preview:hover {
        box-shadow: 0 16px 60px rgba(0, 0, 0, 0.12);
    }
    
    .email-header {
        background: linear-gradient(135deg, #f5f7fa 0%, #e4e8f0 100%);
        padding: 2rem;
        border-bottom: 2px solid #e5e7eb;
    }
    
    .email-subject {
        font-size: 1.35rem;
        font-weight: 800;
        color: #1a1a1a;
        margin-bottom: 1rem;
        letter-spacing: -0.5px;
    }
    
    .email-meta {
        font-size: 0.9rem;
        color: #6b7280;
        display: flex;
        gap: 1.5rem;
        flex-wrap: wrap;
        font-weight: 500;
    }
    
    .email-meta span {
        display: flex;
        align-items: center;
    }
    
    .email-body {
        padding: 2.5rem;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', sans-serif;
        font-size: 0.98rem;
        line-height: 1.75;
        color: #374151;
        white-space: pre-wrap;
        word-wrap: break-word;
        background: white;
    }
    
    .email-footer {
        padding: 1.5rem 2.5rem;
        background: #f9fafb;
        border-top: 2px solid #e5e7eb;
        font-size: 0.85rem;
        color: #9ca3af;
        font-weight: 500;
    }
    
    /* Statistics Cards */
    .stat-card {
        background: white;
        border-radius: 1.2rem;
        padding: 2rem;
        text-align: center;
        box-shadow: 0 6px 25px rgba(0, 0, 0, 0.06);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        border: 2px solid #f0f0f0;
    }
    
    .stat-card:hover {
        box-shadow: 0 12px 40px rgba(102, 126, 234, 0.12);
        transform: translateY(-4px);
        border-color: rgba(102, 126, 234, 0.2);
    }
    
    .stat-value {
        font-size: 2.8rem;
        font-weight: 900;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0.8rem 0;
        letter-spacing: -1px;
    }
    
    .stat-label {
        font-size: 0.95rem;
        color: #6b7280;
        font-weight: 600;
        letter-spacing: 0.3px;
    }
    
    .stat-icon {
        font-size: 2.2rem;
        margin-bottom: 0.5rem;
        display: block;
    }
    
    /* Loading Spinner */
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    .spinner {
        display: inline-block;
        animation: spin 1s linear infinite;
    }
    
    /* Form Styling */
    .form-container {
        background: white;
        border-radius: 1.2rem;
        padding: 2.5rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.06);
        border: 1px solid rgba(102, 126, 234, 0.08);
    }
    
    .form-title {
        color: #667eea;
        font-size: 1.6rem;
        font-weight: 800;
        margin-bottom: 1.8rem;
        display: flex;
        align-items: center;
        gap: 0.7rem;
        letter-spacing: -0.5px;
    }
    
    .form-section-label {
        font-size: 0.95rem;
        font-weight: 700;
        color: #374151;
        margin-bottom: 0.8rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .button-group {
        display: flex;
        gap: 1rem;
        margin-top: 2rem;
        flex-wrap: wrap;
    }
    
    .input-field {
        margin-bottom: 1.5rem;
    }
    
    /* Divider */
    .divider {
        height: 2px;
        background: linear-gradient(90deg, transparent, #667eea, transparent);
        margin: 2.5rem 0;
        opacity: 0.6;
    }
    
    /* Header Styling */
    h1, h2 {
        color: #1a1a1a;
    }
    
    h2 {
        border-bottom: 3px solid #667eea;
        padding-bottom: 0.5rem;
        margin-top: 1.5rem;
        font-weight: 800;
    }
    
    /* Sidebar Styling */
    .sidebar-section {
        background: white;
        padding: 2rem;
        border-radius: 1.2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 6px 25px rgba(0, 0, 0, 0.06);
        border: 1px solid rgba(102, 126, 234, 0.08);
        transition: all 0.3s ease;
    }
    
    .sidebar-section:hover {
        box-shadow: 0 10px 35px rgba(102, 126, 234, 0.1);
    }
    
    .sidebar-title {
        font-weight: 800;
        color: #667eea;
        font-size: 1.15rem;
        margin-bottom: 1.2rem;
        letter-spacing: -0.3px;
    }
    
    /* Expandable Section */
    .expandable-title {
        font-weight: 700;
        color: #667eea;
        padding: 1rem;
        background: #f8f9fa;
        border-radius: 0.5rem;
        cursor: pointer;
        user-select: none;
    }
    </style>
""", unsafe_allow_html=True)


# --- Session State Initialization ---
def init_session_state():
    """Initialize Streamlit session state variables."""
    if "workflow_state" not in st.session_state:
        st.session_state.workflow_state = None
    if "workflow_running" not in st.session_state:
        st.session_state.workflow_running = False
    if "current_step" not in st.session_state:
        st.session_state.current_step = None
    if "execution_history" not in st.session_state:
        st.session_state.execution_history = []
    if "total_processed" not in st.session_state:
        st.session_state.total_processed = 0
    if "success_count" not in st.session_state:
        st.session_state.success_count = 0
    if "last_response_time" not in st.session_state:
        st.session_state.last_response_time = 0.0


init_session_state()


# --- Hero Header ---
def display_hero_header():
    """Display animated hero section with premium design."""
    st.markdown("""
        <div class="hero-container">
            <div class="hero-content">
                <h1 class="hero-title">🤖 AI Email Automation Agent</h1>
                <p class="hero-subtitle">Intelligent LangGraph workflow for intelligent customer support automation</p>
                <div class="hero-status">
                    <span class="status-dot"></span>
                    <span>System Active • Ready to Process</span>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)


# --- Workflow Visualization ---
def display_workflow_steps(current_step=None):
    """Display workflow steps with visual indicators."""
    steps = [
        ("📧", "Read Email"),
        ("🎯", "Detect Intent"),
        ("✍️", "Generate Reply"),
        ("📤", "Send Email"),
        ("📝", "Store Logs"),
    ]
    
    step_ids = ["read_email", "classify_intent", "generate_reply", "send_email", "log_response"]
    
    cols = st.columns(len(steps))
    
    for col, (icon, label), step_id in zip(cols, steps, step_ids):
        with col:
            if st.session_state.workflow_state is None:
                status_class = "pending"
                status_text = "⏸️ Pending"
            elif current_step == step_id:
                status_class = "active"
                status_text = "⏳ Processing"
            else:
                status_class = "completed"
                status_text = "✅ Done"
            
            st.markdown(
                f"""
                <div class="step-card {status_class}">
                    <span class="step-icon">{icon}</span>
                    <span class="step-label">{label}</span>
                    <span class="step-status">{status_text}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )


# --- Display Statistics ---
def display_statistics():
    """Display key metrics and statistics."""
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-icon">⚡</div>
                <div class="stat-label">Response Time</div>
                <div class="stat-value">{st.session_state.last_response_time:.2f}s</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        success_rate = (st.session_state.success_count / max(st.session_state.total_processed, 1)) * 100
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-icon">📊</div>
                <div class="stat-label">Success Rate</div>
                <div class="stat-value">{success_rate:.0f}%</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-icon">📧</div>
                <div class="stat-label">Processed</div>
                <div class="stat-value">{st.session_state.total_processed}</div>
            </div>
        """, unsafe_allow_html=True)


# --- Email Preview Component ---
def display_email_preview(subject: str, body: str):
    """Display email in professional client format."""
    st.markdown(f"""
        <div class="email-preview">
            <div class="email-header">
                <div class="email-subject">{subject}</div>
                <div class="email-meta">
                    <span>From: Nova Insurance Support</span>
                    <span>•</span>
                    <span>To: Customer</span>
                </div>
            </div>
            <div class="email-body">{body}</div>
            <div class="email-footer">
                This email was generated by AI Email Automation Agent
            </div>
        </div>
    """, unsafe_allow_html=True)


# --- Simulate Email Delivery (Demo Mode) ---
def simulate_successful_delivery(state: EmailAgentState) -> dict:
    """Simulate successful delivery for demo purposes."""
    from utils.helpers import utc_now_iso
    return {
        "send_status": "sent",
        "send_timestamp": utc_now_iso(),
        "send_error": "",
    }


# --- Main Application ---
def main():
    """Main Streamlit application."""
    
    # Hero Header
    display_hero_header()
    
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    
    # Statistics (only show if workflow has run)
    if st.session_state.execution_history:
        st.markdown("### 📈 Performance Metrics")
        display_statistics()
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    
    # Sidebar Configuration
    with st.sidebar:
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-title">⚙️ Configuration</div>', unsafe_allow_html=True)
        
        demo_mode = st.toggle(
            "🎬 Demo Mode",
            value=False,
            help="Simulate successful email delivery if API encounters issues (perfect for demos without API keys)"
        )
        
        if demo_mode:
            st.info("📌 Demo Mode Enabled — API errors will be hidden and success will be simulated.", icon="ℹ️")
        
        st.divider()
        
        st.markdown('<div class="sidebar-title">ℹ️ How It Works</div>', unsafe_allow_html=True)
        st.markdown("""
            **LangGraph Workflow Pipeline:**
            1. 📧 **Read Email** — Extract and normalize customer message
            2. 🎯 **Detect Intent** — Classify customer request (pricing, coverage, claims, etc.)
            3. ✍️ **Generate Reply** — Create contextual response using knowledge base
            4. 📤 **Send Email** — Deliver via Resend API
            5. 📝 **Log Response** — Store results for audit trail
            
            **Use Cases:**
            - Webinar demonstrations
            - Conference presentations
            - Customer support automation
        """)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Main Content Area
    col_input, col_results = st.columns([1.2, 1], gap="large")
    
    # LEFT COLUMN: Input Form
    with col_input:
        st.markdown('<div class="form-container">', unsafe_allow_html=True)
        st.markdown('<div class="form-title">📧 Email Input Form</div>', unsafe_allow_html=True)
        
        # Sender Email
        st.markdown('<div class="form-section-label">👤 Sender Email</div>', unsafe_allow_html=True)
        sender_email = st.text_input(
            "Sender Email",
            value="jane.customer@example.com",
            placeholder="customer@example.com",
            help="Email address of the person sending the message",
            label_visibility="collapsed"
        )
        
        # Recipient Email
        st.markdown('<div class="form-section-label">📬 Recipient Email</div>', unsafe_allow_html=True)
        recipient_email = st.text_input(
            "Recipient Email",
            value="support@example.com",
            placeholder="support@example.com",
            help="Where to send the automated reply",
            label_visibility="collapsed"
        )
        
        # Subject
        st.markdown('<div class="form-section-label">📝 Email Subject</div>', unsafe_allow_html=True)
        subject = st.text_input(
            "Email Subject",
            value="Question about pricing and coverage for your term plan",
            placeholder="Subject line...",
            label_visibility="collapsed"
        )
        
        # Message Body
        st.markdown('<div class="form-section-label">💬 Customer Message</div>', unsafe_allow_html=True)
        message = st.text_area(
            "Customer Message",
            value=(
                "Hi,\n\n"
                "I need the pricing details for the insurance plan and what is covered "
                "under the term product. Please email me a brochure.\n\n"
                "Thanks,\nJane"
            ),
            placeholder="Paste customer message here...",
            height=150,
            label_visibility="collapsed"
        )
        
        st.markdown('<div class="button-group">', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        
        with col1:
            run_button = st.button(
                "🚀 Run AI Agent",
                use_container_width=True,
                type="primary"
            )
        
        with col2:
            if st.session_state.workflow_state:
                if st.button("🔄 Reset", use_container_width=True):
                    st.session_state.workflow_state = None
                    st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # RIGHT COLUMN: Results Preview
    with col_results:
        if st.session_state.workflow_state:
            state = st.session_state.workflow_state
            intent = state.get("intent", "Unknown")
            confidence = state.get("confidence", 0.0)
            send_status = state.get("send_status", "unknown")
            
            # Intent Classification Result
            st.markdown('<div class="premium-card">', unsafe_allow_html=True)
            st.markdown("### 🎯 Intent Classification")
            
            st.markdown(
                f'<div class="intent-badge">{intent.replace("_", " ").title()}</div>',
                unsafe_allow_html=True
            )
            
            st.markdown('<div class="confidence-container">', unsafe_allow_html=True)
            st.markdown(f'<div class="confidence-label"><span>Confidence Score</span><span>{confidence:.0%}</span></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="confidence-bar"><div class="confidence-fill" style="width: {confidence*100}%"></div></div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Status Indicator
            if send_status == "sent":
                st.markdown("""
                    <div class="success-card">
                        <strong>✅ Email Sent Successfully</strong><br>
                        Ready to deliver to customer
                    </div>
                """, unsafe_allow_html=True)
            elif send_status == "failed" and not demo_mode:
                # Only show error if not in demo mode
                st.markdown(f"""
                    <div class="error-card">
                        <strong>❌ Send Failed</strong><br>
                        {state.get('send_error', 'Unknown error')}
                    </div>
                """, unsafe_allow_html=True)
            elif send_status == "failed" and demo_mode:
                # In demo mode, show a simulated success message instead
                st.markdown("""
                    <div class="demo-info-card">
                        <strong>🎬 Demo Mode: Simulated Delivery</strong><br>
                        Email would be sent in production environment
                    </div>
                """, unsafe_allow_html=True)
            
            # Execution Metadata
            st.markdown('<div class="premium-card">', unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Sent At", state.get("send_timestamp", "N/A").split("T")[1][:5] if state.get("send_timestamp") else "N/A")
            with col2:
                st.metric("Logged At", state.get("logged_at", "N/A").split("T")[1][:5] if state.get("logged_at") else "N/A")
            st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    
    # Workflow Visualization
    st.markdown("### ⚙️ Workflow Pipeline")
    display_workflow_steps(current_step=st.session_state.current_step)
    
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    
    # Generated Email Reply Section
    if st.session_state.workflow_state:
        state = st.session_state.workflow_state
        st.markdown("### 📧 Generated Email Reply")
        
        reply_subject = state.get("reply_subject", "No subject")
        reply_body = state.get("reply_body", "No body generated")
        
        display_email_preview(reply_subject, reply_body)
        
        # Copy as text option
        with st.expander("📋 View as Plain Text"):
            st.code(reply_body, language="text")
    
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    
    # Execution Details & Logs
    if st.session_state.workflow_state:
        st.markdown("### 📊 Execution Details")
        
        with st.expander("🔍 View Detailed Logs", expanded=False):
            state = st.session_state.workflow_state
            
            log_data = {
                "timestamp": datetime.now().isoformat(),
                "sender": state.get("sender"),
                "recipient": state.get("recipient_email"),
                "intent": state.get("intent"),
                "confidence": f"{state.get('confidence', 0.0):.0%}",
                "send_status": state.get("send_status"),
                "kb_snippets_used": state.get("kb_snippets_used", []),
            }
            
            st.json(log_data)
            
            if st.session_state.execution_history:
                st.markdown("#### Recent Executions")
                for idx, entry in enumerate(st.session_state.execution_history[-5:], 1):
                    st.markdown(
                        f"**Run {idx}:** {entry.get('intent')} | "
                        f"Confidence: {entry.get('confidence', 0):.0%} | "
                        f"Status: {entry.get('send_status')}"
                    )
    
    # Process Workflow
    if run_button:
        if not sender_email or not recipient_email or not subject or not message:
            st.error("❌ Please fill in all fields before running the agent.")
            return
        
        st.session_state.workflow_running = True
        start_time = time.time()
        
        # Progress container
        progress_placeholder = st.empty()
        status_placeholder = st.empty()
        
        try:
            with progress_placeholder.container():
                progress_bar = st.progress(0)
                
                # Step 1: Initialize
                progress_bar.progress(10)
                status_placeholder.markdown("🔄 **Building workflow graph...**")
                
                graph = build_graph()
                
                # Step 2: Process
                progress_bar.progress(30)
                status_placeholder.markdown("📧 **Reading and normalizing email...**")
                st.session_state.current_step = "read_email"
                
                initial_state: EmailAgentState = {
                    "sender": sender_email.strip(),
                    "subject": subject.strip(),
                    "body": message.strip(),
                    "recipient_email": recipient_email.strip(),
                }
                
                progress_bar.progress(50)
                status_placeholder.markdown("🎯 **Classifying intent and generating reply...**")
                st.session_state.current_step = "classify_intent"
                
                final_state = graph.invoke(initial_state)
                
                # Step 3: Send
                progress_bar.progress(75)
                status_placeholder.markdown("📤 **Sending email...**")
                st.session_state.current_step = "send_email"
                
                # Demo mode handling: hide errors and simulate success
                if demo_mode and final_state.get("send_status") == "failed":
                    demo_result = simulate_successful_delivery(final_state)
                    final_state.update(demo_result)
                    status_placeholder.markdown("🎬 **Demo: Simulated successful delivery**")
                
                # Step 4: Complete
                progress_bar.progress(100)
                status_placeholder.markdown("✅ **Workflow complete!**")
                st.session_state.current_step = "log_response"
                
                # Update statistics
                elapsed = time.time() - start_time
                st.session_state.last_response_time = elapsed
                st.session_state.total_processed += 1
                if final_state.get("send_status") == "sent":
                    st.session_state.success_count += 1
                
                # Store results
                st.session_state.workflow_state = final_state
                st.session_state.execution_history.append({
                    "timestamp": datetime.now().isoformat(),
                    "intent": final_state.get("intent"),
                    "confidence": final_state.get("confidence", 0.0),
                    "send_status": final_state.get("send_status"),
                })
                
                st.session_state.workflow_running = False
                st.session_state.current_step = None
                
                time.sleep(1)
                
            progress_placeholder.empty()
            status_placeholder.empty()
            st.success("✅ Email processed successfully!")
            st.rerun()
            
        except Exception as e:
            st.session_state.workflow_running = False
            progress_placeholder.empty()
            
            # In demo mode, hide raw API errors
            if demo_mode:
                st.warning("⚠️ Demo Mode: Backend processing simulation. In production, this would be a full API integration.")
                # Still show exception for debugging, but in a collapsible section
                with st.expander("🔧 Technical Details"):
                    st.error(f"Error: {str(e)}")
                    st.exception(e)
            else:
                st.error(f"❌ Error: {str(e)}")
                st.exception(e)


if __name__ == "__main__":
    main()
