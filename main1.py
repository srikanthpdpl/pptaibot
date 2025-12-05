import streamlit as st
from docx import Document
from io import BytesIO
import asyncio
from no_use_crew import crew
import tempfile
from openai import OpenAI

client = OpenAI()

st.set_page_config(page_title="PPT AI Slides", layout="wide")

# ---- SESSION STATE ----
if "messages" not in st.session_state:
    st.session_state.messages = []
if "uploaded_file" not in st.session_state:
    st.session_state.uploaded_file = None

# ---- SIDEBAR ----
with st.sidebar:
    st.title("📄 Uploaded Document")
    uploaded = st.file_uploader("Upload DOCX", type=["docx"])
    if uploaded:
        st.session_state.uploaded_file = uploaded
        st.success("File ready!")

# ---- MAIN CHAT WINDOW ----
st.markdown(
    """
    <style>
        .chat-container { max-height: 80vh; overflow-y: auto; padding: 10px; }
        .user-msg { background:#090d06; padding:10px;border-radius:10px;margin:5px;}
        .ai-msg { background:#090d06; padding:10px;border-radius:10px;margin:5px;}
        .input-row { display:flex; gap:10px; }
        .input-box { flex:1; }
        .send-btn { width:60px; }
        .upload-btn { font-size:20px; cursor:pointer; margin-right:5px; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("💬 PPT Generator")

# Chat history UI
chat_container = st.container()
with chat_container:
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    for m in st.session_state.messages:
        if m["role"] == "user":
            st.markdown(f"<div class='user-msg'>{m['content']}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='ai-msg'>{m['content']}</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ---- INPUT AREA ----
col1, col2 = st.columns([10, 1])

with col1:
    user_input = st.text_input("Message", placeholder="Ask something...", label_visibility="collapsed")

with col2:
    send = st.button("↑", use_container_width=True)


if send and user_input:
    # append user question
    st.session_state.messages.append({"role": "user", "content": user_input})

    # Check if user asks to summarize uploaded file
    if user_input and st.session_state.uploaded_file:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp_file:
            tmp_file.write(st.session_state.uploaded_file.getvalue())
            file_path = tmp_file.name
        with st.spinner("Generating document..."):
            answer = crew.kickoff(inputs={"file_path": file_path})
    else:
        with st.spinner("Thinking..."):
            answer = "I received your message. (Add LLM call here.)"

    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()
