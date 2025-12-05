

import streamlit as st
import tempfile
from no_use_crew import crew

st.title("📄 PPT Generator")
st.write("Upload a Word document (.docx) and get an AI-generated summary using CrewAI.")

uploaded_file = st.file_uploader("Upload your .docx file", type=["docx"])

if uploaded_file:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        file_path = tmp_file.name

    if st.button("Generate Document"):
        with st.spinner("Reading and summarizing document..."):
            result = crew.kickoff(inputs={"file_path": file_path})
        st.success("✅ Summary generated successfully!")
        st.subheader("Summary:")
        st.write(result)
