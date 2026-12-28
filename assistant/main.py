"""The web app: one page and one API route."""

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from assistant.agent import Agent
from assistant.demo import DemoLLM
from assistant.llm import LLM, LLMError

load_dotenv()
PAGE = Path(__file__).resolve().parent.parent / "static" / "index.html"
app = FastAPI(title="Internship Assistant")


class Job(BaseModel):
    text: str = Field(max_length=15000)


def get_llm():
    """Use the real LLM if there is a key, otherwise demo mode."""
    key = os.getenv("LLM_API_KEY", "").strip()
    if not key:
        return DemoLLM()
    return LLM(
        key,
        os.getenv("LLM_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai"),
        os.getenv("LLM_MODEL", "gemini-3.8-flash"),
    )


@app.get("/")
def home():
    return FileResponse(PAGE)


@app.post("/api/check")
def check(job: Job):
    if len(job.text.strip()) < 40:
        raise HTTPException(400, "Please paste the full job description.")
    llm = get_llm()
    try:
        result = Agent(llm).run(job.text.strip())
    except LLMError as error:
        raise HTTPException(502, str(error)) from error
    return {**result, "demo": isinstance(llm, DemoLLM)}
