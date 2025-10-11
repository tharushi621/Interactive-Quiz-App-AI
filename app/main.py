from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
import tempfile
import os
from dotenv import load_dotenv

# Load .env variables
load_dotenv()

app = FastAPI()

# Allow all origins (frontend & backend can talk to AI)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize OpenAI client using key from .env
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
model = os.getenv("MODEL", "gpt-4o-mini")

@app.post("/generate_quiz")
async def generate_quiz(file: UploadFile = File(...)):
    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False) as temp_file:
        temp_file.write(await file.read())
        file_path = temp_file.name

    # Read text content (simple text extraction)
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    prompt = f"""Generate 5 multiple-choice questions from the following study material:
    {content}

    Each question should include 4 options and specify the correct answer."""

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a quiz generation assistant."},
                {"role": "user", "content": prompt}
            ]
        )

        quiz_text = response.choices[0].message.content.strip()
        return {"quiz": quiz_text}

    except Exception as e:
        return {"error": str(e)}
