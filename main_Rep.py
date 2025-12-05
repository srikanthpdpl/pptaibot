import streamlit as st
import tempfile
import threading
import queue
import re
import io
import time
from contextlib import redirect_stdout
from no_use_crew import crew

ANSI_ESCAPE = re.compile(r'''
    \x1B   # ESC
    (?:    # 7-bit C1 Fe (except CSI)
        [@-Z\\-_]
    |      # or [ for CSI, followed by a control sequence
        \[
        [0-?]*  # Parameter bytes
        [ -/]*  # Intermediate bytes
        [@-~]   # Final byte
    )
''', re.VERBOSE)

def clean_ansi(text):
    """Remove ANSI escape codes and return clean text."""
    return ANSI_ESCAPE.sub('', text)

# -------------------- PAGE CONFIG --------------------
st.set_page_config(page_title="PPT AI Slides", layout="wide")
st.title("💬 PPT Generator")

# ---- SIDEBAR ----
with st.sidebar:
    st.title("📄 Uploaded Document")
    uploaded = st.file_uploader("Upload DOCX", type=["docx"])
    if uploaded:
        st.success("✅ File ready!")
    theme_choice = st.selectbox(
        "Choose a presentation theme:",
        ["corporate_blue", "dark_tech", "minimal_white","vibrant_orange"]
    )

# ---- USER INPUT ----
user_input = st.text_input("Ask to create PPT from the uploaded file:")



# -------------------- BACKGROUND CREW RUNNER --------------------
def run_crew_background(file_path, log_queue, result_queue):
    """
    Runs the CrewAI pipeline in a separate thread and pushes logs to a queue.
    """
    class QueueWriter(io.StringIO):
        def write(self, s):
            log_queue.put(s)
            return len(s)

    fake_stdout = QueueWriter()

    try:
        with redirect_stdout(fake_stdout):
            result = crew.kickoff(inputs={"file_path": file_path,"theme_name": theme_choice})
        result_queue.put(result)
    except Exception as e:
        result_queue.put(e)



# ========================= STREAMING LOGS =========================
def stream_logs_realtime(log_queue, result_queue, log_block):
    logs = ""

    while True:
        try:
            while not log_queue.empty():
                raw = log_queue.get_nowait()
                cleaned = clean_ansi(raw)

                # --------- Smart Formatting for readability ---------
                cleaned = cleaned.replace("╭","┌").replace("╮","┐")
                cleaned = cleaned.replace("╰","└").replace("╯","┘")
                cleaned = cleaned.replace("│","│").replace("─","─")

                if "Crew Execution Started" in cleaned:
                    cleaned = "\n\n### 🚀 Crew Execution Started\n"

                if "Agent" in cleaned and "Running" in cleaned:
                    cleaned = f"\n#### 🤖 {cleaned.strip()}\n"

                if "Thought" in cleaned:
                    cleaned = f"- 💡 {cleaned.strip()}\n"

                if "Action" in cleaned:
                    cleaned = f"- 🔧 {cleaned.strip()}\n"

                if "Final Answer" in cleaned:
                    cleaned = "\n### 🏁 Final Output Generated\n"

                logs += cleaned

            log_block.markdown(f"```text\n{logs}\n```", unsafe_allow_html=True)

            if not result_queue.empty():
                return result_queue.get(), logs

            time.sleep(0.2)

        except Exception as e:
            log_block.markdown(f"```text\nLOG STREAM ERROR: {str(e)}\n```")
            break



# -------------------- MAIN EXECUTION --------------------
if st.button("🚀 Generate") and uploaded:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp_file:
        tmp_file.write(uploaded.getvalue())
        file_path = tmp_file.name

    st.info("⚙️ Running CrewAI pipeline...")
    log_placeholder = st.empty()

    log_queue = queue.Queue()
    result_queue = queue.Queue()

    # Run CrewAI in background thread
    thread = threading.Thread(
        target=run_crew_background,
        args=(file_path, log_queue, result_queue),
        daemon=True,
    )
    thread.start()

    # Stream logs in real-time
    with st.spinner("Agents working... generating slides ⏳"):
        result, logs = stream_logs_realtime(log_queue, result_queue, log_placeholder)

    st.success("✅ CrewAI pipeline finished!")
    st.info("✅ CrewAI pipeline finished!")

    # Display final logs (different key again to avoid collisions)
    # st.text_area("📜 Final Logs", logs, height=300, key="final_logs")

    # Handle output PPTX
    pptx_path = None
    if isinstance(result, dict) and "output" in result:
        pptx_path = result["output"]
    elif isinstance(result, str) and result.endswith(".pptx"):
        pptx_path = result

    if pptx_path and pptx_path.endswith(".pptx"):
        with open(pptx_path, "rb") as f:
            st.download_button(
                label="⬇️ Download Generated Presentation",
                data=f,
                file_name="generated_presentation.pptx",
                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                key="download_button",
            )
    else:
        st.warning("⚠️ No presentation file found. Check logs for details.")
