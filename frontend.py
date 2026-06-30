import streamlit as st
import requests

st.set_page_config(
    page_title="AI In Your Bucket",
    page_icon="🪣",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── Custom CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

* { font-family: 'Inter', sans-serif; }

/* Page background */
.stApp {
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    min-height: 100vh;
}

/* Hide default Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem 6rem 3rem; max-width: 900px; margin: 0 auto; }

/* ── Header ── */
.chat-header {
    text-align: center;
    padding: 2rem 0 1.5rem 0;
    margin-bottom: 1rem;
}
.chat-header h1 {
    font-size: 2.2rem;
    font-weight: 700;
    background: linear-gradient(90deg, #a78bfa, #60a5fa, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
}
.chat-header p {
    color: rgba(255,255,255,0.45);
    font-size: 0.9rem;
    margin-top: 0.4rem;
}

/* ── Chat area wrapper ── */
.chat-area {
    display: flex;
    flex-direction: column;
    gap: 0;
    padding-bottom: 1rem;
}

/* ── Message rows ── */
.msg-row {
    display: flex;
    align-items: flex-end;
    gap: 0.75rem;
    animation: fadeSlideIn 0.3s ease;
    padding: 0.7rem 0;
    border-bottom: 1px solid rgba(255,255,255,0.06);
}
.msg-row:last-of-type { border-bottom: none; }
.msg-row.user   { flex-direction: row-reverse; }
.msg-row.bot    { flex-direction: row; }

@keyframes fadeSlideIn {
    from { opacity: 0; transform: translateY(12px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* ── Avatars ── */
.avatar {
    width: 38px; height: 38px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.1rem;
    flex-shrink: 0;
}
.avatar.user { background: linear-gradient(135deg, #7c3aed, #4f46e5); }
.avatar.bot  { background: linear-gradient(135deg, #0ea5e9, #0284c7); }

/* ── Bubbles ── */
.bubble {
    max-width: 70%;
    padding: 0.85rem 1.1rem;
    border-radius: 18px;
    font-size: 0.95rem;
    line-height: 1.6;
    word-wrap: break-word;
}
.bubble.user {
    background: linear-gradient(135deg, #7c3aed, #4f46e5);
    color: #fff;
    border-bottom-right-radius: 4px;
    box-shadow: 0 4px 20px rgba(124,58,237,0.35);
}
.bubble.bot {
    background: rgba(255,255,255,0.07);
    color: rgba(255,255,255,0.92);
    border: 1px solid rgba(255,255,255,0.1);
    border-bottom-left-radius: 4px;
    backdrop-filter: blur(10px);
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
}

/* ── Thinking bubble ── */
.thinking-bubble {
    display: flex; gap: 5px; align-items: center;
    padding: 0.85rem 1.1rem;
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 18px;
    border-bottom-left-radius: 4px;
    backdrop-filter: blur(10px);
}
.thinking-bubble span {
    width: 8px; height: 8px;
    background: #60a5fa;
    border-radius: 50%;
    display: inline-block;
    animation: bounce 1.2s infinite;
}
.thinking-bubble span:nth-child(2) { animation-delay: 0.2s; }
.thinking-bubble span:nth-child(3) { animation-delay: 0.4s; }

@keyframes bounce {
    0%, 80%, 100% { transform: translateY(0); opacity: 0.4; }
    40%           { transform: translateY(-6px); opacity: 1; }
}

/* ── Metrics bar ── */
.metrics-bar {
    display: flex;
    gap: 0.6rem;
    margin-top: 1rem;
    padding: 0.9rem 1.2rem;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px;
    backdrop-filter: blur(8px);
    flex-wrap: wrap;
    animation: fadeSlideIn 0.4s ease;
}
.metric-item {
    flex: 1;
    min-width: 100px;
    text-align: center;
}
.metric-label {
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: rgba(255,255,255,0.4);
    margin-bottom: 0.25rem;
}
.metric-value {
    font-size: 1.05rem;
    font-weight: 700;
    color: #a78bfa;
}
.metric-icon { margin-right: 4px; }
.metrics-title {
    width: 100%;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: rgba(255,255,255,0.3);
    margin-bottom: 0.5rem;
}

/* ── Sidebar toggle area ── */
.settings-badge {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 4px 12px;
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 20px;
    font-size: 0.78rem;
    color: rgba(255,255,255,0.5);
}

/* ── Input box container ── */
[data-testid="stBottom"] {
    background: transparent !important;
}
[data-testid="stBottom"] > div {
    background: linear-gradient(180deg, transparent 0%, rgba(15,12,41,0.92) 30%) !important;
    padding: 1rem 0 1.5rem 0 !important;
}
/* Narrow + center the input */
[data-testid="stChatInput"] {
    max-width: 680px !important;
    margin: 0 auto !important;
    display: block !important;
}
.stChatInput > div {
    border-radius: 16px !important;
    background: rgba(255,255,255,0.07) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    box-shadow: 0 4px 30px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.08) !important;
    backdrop-filter: blur(12px) !important;
    padding: 0.2rem 0.5rem !important;
}
.stChatInput input, .stChatInput textarea {
    color: #fff !important;
    font-family: 'Inter', sans-serif !important;
    background: transparent !important;
    font-size: 0.95rem !important;
}
.stChatInput input::placeholder, .stChatInput textarea::placeholder {
    color: rgba(255,255,255,0.3) !important;
}
/* Send button */
.stChatInput button {
    background: linear-gradient(135deg, #7c3aed, #4f46e5) !important;
    border-radius: 10px !important;
    border: none !important;
    color: #fff !important;
}

/* Divider */
hr { border-color: rgba(255,255,255,0.08) !important; }

/* Clear button */
.stButton > button {
    background: rgba(255,255,255,0.05) !important;
    color: rgba(255,255,255,0.6) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    font-size: 0.8rem !important;
    padding: 0.3rem 0.9rem !important;
    transition: all 0.2s;
}
.stButton > button:hover {
    background: rgba(255,255,255,0.1) !important;
    color: #fff !important;
}
</style>
""", unsafe_allow_html=True)

# ── Backend URL ───────────────────────────────────────────────────────────
API_URL = "http://localhost:8000/generate"

# ── Session state ─────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "metrics_history" not in st.session_state:
    st.session_state.metrics_history = []

# ── Header ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="chat-header">
    <h1>🪣 AI In Your Bucket</h1>
    <p>Locally hosted · Edge-compressed · Private by design</p>
</div>
""", unsafe_allow_html=True)

# ── Clear chat button ─────────────────────────────────────────────────────
col_l, col_r = st.columns([6, 1])
with col_r:
    if st.button("🗑 Clear", key="clear_btn"):
        st.session_state.messages = []
        st.session_state.metrics_history = []
        st.rerun()

st.markdown("<hr>", unsafe_allow_html=True)


# ── Helper: render a single message bubble ────────────────────────────────
def render_bubble(role: str, content: str):
    if role == "user":
        st.markdown(f"""
        <div class="msg-row user">
            <div class="avatar user">🧑</div>
            <div class="bubble user">{content}</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="msg-row bot">
            <div class="avatar bot">🤖</div>
            <div class="bubble bot">{content}</div>
        </div>
        """, unsafe_allow_html=True)


# ── Helper: render metrics bar ───────────────────────────────────────────
def render_metrics(m: dict):
    if not m:
        return
    st.markdown(f"""
    <div class="metrics-bar">
        <div class="metrics-title">⚡ Inference Metrics</div>
        <div class="metric-item">
            <div class="metric-label">TTFT</div>
            <div class="metric-value">{m.get('ttft',0):.3f}s</div>
        </div>
        <div class="metric-item">
            <div class="metric-label">Decode Time</div>
            <div class="metric-value">{m.get('decode',0):.3f}s</div>
        </div>
        <div class="metric-item">
            <div class="metric-label">Inference</div>
            <div class="metric-value">{m.get('inference',0):.3f}s</div>
        </div>
        <div class="metric-item">
            <div class="metric-label">Latency</div>
            <div class="metric-value">{m.get('latency',0):.3f}s</div>
        </div>
        <div class="metric-item">
            <div class="metric-label">Throughput</div>
            <div class="metric-value">{m.get('throughput',0):.1f} tok/s</div>
        </div>
        <div class="metric-item">
            <div class="metric-label">Tokens</div>
            <div class="metric-value">{m.get('num_tokens',0)}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ── Display chat history ──────────────────────────────────────────────────
for i, message in enumerate(st.session_state.messages):
    render_bubble(message["role"], message["content"])
    # Show metrics after each assistant message
    if message["role"] == "assistant":
        msg_index = sum(1 for m in st.session_state.messages[:i+1] if m["role"] == "assistant") - 1
        if msg_index < len(st.session_state.metrics_history):
            render_metrics(st.session_state.metrics_history[msg_index])


# ── Chat input ────────────────────────────────────────────────────────────
if prompt := st.chat_input("Ask your local model anything…"):
    # Show user bubble immediately
    st.session_state.messages.append({"role": "user", "content": prompt})
    render_bubble("user", prompt)

    # Show thinking animation
    thinking_placeholder = st.empty()
    thinking_placeholder.markdown("""
    <div class="msg-row bot">
        <div class="avatar bot">🤖</div>
        <div class="thinking-bubble">
            <span></span><span></span><span></span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    payload = {
        "messages": st.session_state.messages,
        "max_tokens": 150,
        "temperature": 0.7
    }

    try:
        response = requests.post(API_URL, json=payload, timeout=120)
        response.raise_for_status()
        data = response.json()
        answer  = data.get("text", "No response received.")
        metrics = data.get("metrics", {})
    except requests.exceptions.ConnectionError:
        answer  = "⚠️ Cannot reach the backend. Make sure `python backend.py` is running on port 8000."
        metrics = {}
    except requests.exceptions.RequestException as e:
        answer  = f"⚠️ Backend error: {e}"
        metrics = {}

    # Replace thinking dots with real answer
    thinking_placeholder.empty()
    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.session_state.metrics_history.append(metrics)

    render_bubble("assistant", answer)
    render_metrics(metrics)
