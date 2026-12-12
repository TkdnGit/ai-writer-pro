
import os
from io import BytesIO

import fitz
from docx import Document
from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from openai import OpenAI

load_dotenv(
    os.path.join(os.path.dirname(__file__), ".env"),
    override=True
)

api_key = os.getenv("OPENAI_API_KEY")
model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

app = FastAPI(title="AI Writer Pro API")

client = OpenAI(api_key=api_key) if api_key else None

MAX_FILE_SIZE = 10 * 1024 * 1024


def extract_text(filename, content):
    extension = filename.lower().split(".")[-1]

    if extension == "txt":
        return content.decode("utf-8-sig")

    if extension == "pdf":
        pdf = fitz.open(stream=content, filetype="pdf")
        return "\n".join(page.get_text() for page in pdf)

    if extension == "docx":
        doc = Document(BytesIO(content))
        return "\n".join(p.text for p in doc.paragraphs)

    raise ValueError("Unsupported file format")


@app.get("/")
def home():
    return {"message": "AI Writer Pro API is running"}


@app.post("/write")
async def write_content(
    file: UploadFile = File(...),
    task: str = Form("Summarize this document")
):
    if not client:
        raise HTTPException(500, "OpenAI API key is not configured")

    if not file.filename:
        raise HTTPException(400, "Filename is required")

    try:
        content = await file.read()

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(413, "Maximum file size is 10 MB")

        text = extract_text(file.filename, content)

        if not text.strip():
            raise HTTPException(400, "No readable text found")

        result = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a professional AI writing assistant."
                },
                {
                    "role": "user",
                    "content": f"Task: {task}\n\nDocument:\n{text[:30000]}"
                }
            ],
            temperature=0.7
        )

        return {
            "filename": file.filename,
            "task": task,
            "extracted_characters": len(text),
            "generated_content": result.choices[0].message.content
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(500, detail=str(e))

    finally:
        await file.close()
