
import streamlit as st
import requests

import os

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/") + "/write"

st.set_page_config(
    page_title="AI Writer Pro",
    page_icon="✍️",
    layout="wide"
)

st.title("✍️ AI Writer Pro")
st.caption("Your AI-powered writing assistant")

uploaded_file = st.file_uploader(
    "Upload your document",
    type=["pdf", "docx", "txt"]
)

task = st.selectbox(
    "Select your task",
    [
        "Summarize this document",
        "Rewrite this document professionally",
        "Improve grammar and writing",
        "Generate an article based on this document",
        "Extract key points"
    ]
)

if st.button("Generate with AI", type="primary"):

    if uploaded_file is None:
        st.warning("Please upload a document first.")

    else:
        try:
            with st.spinner("AI is processing your document..."):

                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type
                    )
                }

                data = {"task": task}

                response = requests.post(
                    API_URL,
                    files=files,
                    data=data,
                    timeout=120
                )

                response.raise_for_status()
                result = response.json()

            st.success("Content generated successfully!")

            st.subheader("AI Generated Content")

            st.write(result["generated_content"])

            st.download_button(
                "Download Result",
                data=result["generated_content"],
                file_name="ai_generated_content.txt",
                mime="text/plain"
            )

        except requests.RequestException as e:
            st.error(f"API Error: {e}")

        except Exception as e:
            st.error(f"Unexpected error: {e}")
