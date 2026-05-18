# 🚀 Streamlit Frontend - Quick Start Guide

Your LangGraph email automation workflow now has a beautiful, interactive Streamlit dashboard!

## 📋 What You Get

✅ **Modern Web Dashboard** — Professional UI suitable for webinars & conferences  
✅ **Real-time Processing** — See results instantly  
✅ **Workflow Visualization** — 5-step progress tracking  
✅ **Intent Classification** — Display detected intent + confidence  
✅ **Generated Reply Preview** — See the email before sending  
✅ **Status Indicators** — Success/failure notifications  
✅ **Demo Mode** — Simulate successful delivery if API fails  

## ⚙️ Installation

### 1. Install Dependencies
```bash
cd c:\Users\HP\Downloads\langgraph-email-agent-demo
pip install -r requirements.txt
```

If you don't have Streamlit installed yet:
```bash
pip install streamlit>=1.28.0
```

### 2. Set Environment Variables (Optional)

Create a `.env` file in the project root:
```bash
# .env
RESEND_API_KEY=re_your_api_key_here
```

Or set in your shell:
```bash
# macOS/Linux
export RESEND_API_KEY="your_key"

# Windows PowerShell
$env:RESEND_API_KEY="your_key"
```

## 🚀 Running the App

### Start the Dashboard
```bash
streamlit run app.py
```

This will:
- Start a local web server (usually http://localhost:8501)
- Open your browser automatically
- Display the interactive dashboard

### Test the Demo

1. **Fill in the form:**
   - Sender Email: `jane.customer@example.com` (pre-filled)
   - Recipient Email: `support@example.com` (pre-filled)
   - Subject: `Question about pricing` (pre-filled)
   - Message: `Can you tell me more?` (pre-filled)

2. **Click "🚀 Run AI Agent"**

3. **Watch the workflow execute:**
   - 📧 Read Email
   - 🎯 Classify Intent
   - ✍️ Generate Reply
   - 📤 Send Email
   - 📝 Log Response

4. **See results:**
   - Intent classification
   - Confidence score
   - Generated email reply
   - Delivery status

## 🎬 Demo Mode

Enable **Demo Mode** in the sidebar to:
- Simulate successful email delivery if Resend API is unavailable
- Perfect for webinar demonstrations without needing API keys
- Shows complete workflow even if backend APIs are down

## 🎨 UI Features

### Left Column: Email Input
- Sender email address
- Recipient email address
- Email subject
- Customer message (text area)
- Run button
- Reset button

### Right Column: Results Preview
- Intent badge (e.g., "Pricing Request")
- Confidence score with progress bar
- Workflow status (✅ sent, ❌ failed)
- Timestamps

### Workflow Progress
- Visual representation of all 5 workflow steps
- Shows current step, completed steps, pending steps
- Real-time progress updates

### Generated Reply
- Subject line
- Full email body in a container
- Code block for easy copying

### Logs Viewer
- Expandable detailed logs section
- JSON format for easy parsing
- Execution history (last 5 runs)

## 💡 Usage Examples

### Basic Demo
```bash
streamlit run app.py
# Fill form and click "Run AI Agent"
```

### Webinar Demo (with Demo Mode enabled)
```bash
streamlit run app.py
# Enable "Demo Mode" toggle in sidebar
# No API keys needed!
# Shows complete workflow
```

### Load Test Multiple Emails
1. Run the app
2. Fill in different email scenarios
3. Click "Run AI Agent" for each
4. See execution history grow

## 🔧 Customization

### Change Default Email
Edit `app.py` and modify the `value=` parameters:
```python
sender_email = st.text_input(
    "Sender Email",
    value="your-custom-email@example.com",  # Change this
    ...
)
```

### Add Custom Intent Examples
Edit `agents/classifier.py` to add more intent types

### Change Styling
Modify the CSS in the `st.markdown()` section near the top of `app.py`

## 📊 Workflow Architecture

The Streamlit frontend calls your existing LangGraph backend:

```
Streamlit Dashboard (app.py)
         ↓
    LangGraph Graph (graph.py)
         ↓
    5 Agent Nodes:
    1. read_email (classifier.py)
    2. classify_intent (classifier.py)
    3. generate_reply (generator.py)
    4. send_email (sender.py)
    5. log_response (logger.py)
         ↓
    Results → Display in Dashboard
```

**Nothing in your backend changes!** The frontend just visualizes the workflow.

## ✅ Key Features

| Feature | Status |
|---------|--------|
| Modern UI | ✅ |
| Input forms | ✅ |
| Real-time processing | ✅ |
| Workflow visualization | ✅ |
| Intent display | ✅ |
| Confidence score | ✅ |
| Reply preview | ✅ |
| Status indicators | ✅ |
| Logs viewer | ✅ |
| Demo mode | ✅ |
| Error handling | ✅ |
| Responsive design | ✅ |

## 🐛 Troubleshooting

### Port Already in Use
```bash
streamlit run app.py --logger.level=debug --server.port=8502
```

### Missing Dependencies
```bash
pip install -r requirements.txt --upgrade
```

### API Key Not Loading from .env
- Ensure `.env` file is in the project root
- Check file permissions
- Restart the Streamlit app after creating `.env`

### Email Not Sending
- Check `RESEND_API_KEY` is correct
- Enable Demo Mode to simulate delivery
- Check logs for error details

## 📱 Responsive Design

The dashboard works on:
- 💻 Desktop (recommended for demos)
- 📱 Mobile/tablet (for quick testing)
- 🖥️ Ultra-wide (presentations)

Best viewed in **1920x1080** or higher for webinar presentations.

## 🎓 For Developers

### Running in Development Mode
```bash
streamlit run app.py --logger.level=debug
```

### Modifying the Code
1. Edit `app.py`
2. Save the file
3. Streamlit auto-reloads (usually within 1-2 seconds)
4. Click "Rerun" if needed

### Adding New Features
- Follow the existing pattern in `app.py`
- Use Streamlit components (st.button, st.text_input, etc.)
- Call `graph.invoke()` to process emails
- Display results with st.markdown() and custom CSS

## 📚 Further Reading

- [Streamlit Documentation](https://docs.streamlit.io/)
- [LangGraph Documentation](https://python.langchain.com/docs/langgraph)
- See `README.md` for backend architecture details

## 🎉 You're Ready!

```bash
streamlit run app.py
```

Your professional, webinar-ready email automation dashboard is now live! 🚀

---

**Questions?** Check the main README.md or explore the code!
