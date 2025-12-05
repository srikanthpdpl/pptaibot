import asyncio
import io
import sys
import streamlit as st
from contextlib import redirect_stdout
from no_use_crew import crew


# Helper: Streamlit-safe async runner
def run_async(coro):
    """Run async coroutines safely inside Streamlit."""
    try:
        return asyncio.run(coro)
    except RuntimeError:
        # Workaround for event loop already running (on Streamlit Cloud)
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(coro)


# Main UI
st.set_page_config(page_title="Word → PowerPoint AI", layout="centered")
st.title("📄 ➜ 🎨 Word2PPT AI Assistant")
st.markdown("Upload a `.docx` file and watch CrewAI generate a presentation!")

uploaded_file = st.file_uploader("Choose a Word (.docx) file", type=["docx"])

if uploaded_file:
    file_path = f"/tmp/{uploaded_file.name}"
    with open(file_path, "wb") as f:
        f.write(uploaded_file.read())

    st.markdown("---")
    st.info("Click **Generate Presentation** to start the CrewAI pipeline.")

    if st.button("🚀 Generate Presentation"):
        st.markdown("### 🧠 Running AI Crew...")
        logs_placeholder = st.empty()  # For live logs
        # spinner_placeholder = st.empty()

        # Redirect CrewAI verbose logs
        log_output = io.StringIO()

        try:
            with st.spinner("Agents at work... this may take a few minutes ⏳"):
                with redirect_stdout(log_output):
                    result = run_async(crew.kickoff_async(inputs={"file_path": file_path}))

                # Show captured logs
                logs_text = log_output.getvalue()
                logs_placeholder.text_area("🔍 Crew Logs", logs_text, height=300)

            st.empty()
            st.success("✅ Presentation generated successfully!")

            # Display or allow download
            if isinstance(result, dict) and "output" in result:
                pptx_path = result["output"]
            else:
                pptx_path = result

            if pptx_path and pptx_path.endswith(".pptx"):
                with open(pptx_path, "rb") as f:
                    st.download_button(
                        label="⬇️ Download Presentation",
                        data=f,
                        file_name=uploaded_file.name.replace(".docx", ".pptx"),
                        mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                    )
            else:
                st.warning("⚠️ Presentation file not found. Check Crew output or logs.")

        except Exception as e:
            st.empty()
            st.error("🚨 An error occurred while running the Crew:")
            st.exception(e)

else:
    st.info("Please upload a `.docx` file to begin.")
