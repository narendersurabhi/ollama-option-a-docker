import os
from typing import Optional, List, Dict
from fastapi import FastAPI
from pydantic import BaseModel, Field
from openai import OpenAI

OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "http://ollama:11434/v1")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "ollama")
DEFAULT_LANGUAGE = os.getenv("DEFAULT_LANGUAGE", "python")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "qwen2.5-coder:7b")

client = OpenAI(base_url=OPENAI_BASE_URL, api_key=OPENAI_API_KEY)
app = FastAPI(title="Codegen Service (All-in-Docker)", version="0.1.0")

LANG_STOPS: Dict[str, List[str]] = {
    "python": ["\n\n# Tests", "\nif __name__ == '__main__':", "```"],
    "typescript": ["\n\n// Tests", "```"],
    "javascript": ["\n\n// Tests", "```"],
    "java": ["\n\n// Tests", "```"],
    "go": ["\n\n// Tests", "```"],
}

def stops_for(lang: str) -> List[str]:
    return LANG_STOPS.get(lang.lower(), ["```"])

class CompleteReq(BaseModel):
    prompt: str = Field(..., description="Instruction or incomplete code")
    language: str = Field(default=DEFAULT_LANGUAGE)
    model: str = Field(default=DEFAULT_MODEL)
    temperature: float = Field(default=0.2, ge=0.0, le=1.0)
    top_p: float = Field(default=0.9, ge=0.0, le=1.0)
    max_tokens: int = Field(default=512, ge=1, le=4096)
    n: int = Field(default=1, ge=1, le=4)

class InfillReq(BaseModel):
    prefix: str
    suffix: str
    language: str = Field(default=DEFAULT_LANGUAGE)
    model: str = Field(default=DEFAULT_MODEL)
    temperature: float = Field(default=0.2, ge=0.0, le=1.0)
    top_p: float = Field(default=0.9, ge=0.0, le=1.0)
    max_tokens: int = Field(default=512, ge=1, le=4096)

class RefactorReq(BaseModel):
    source: str = Field(..., description="Original code to modify")
    instructions: str = Field(..., description="What to change and constraints")
    language: str = Field(default=DEFAULT_LANGUAGE)
    model: str = Field(default=DEFAULT_MODEL)
    temperature: float = Field(default=0.2, ge=0.0, le=1.0)
    top_p: float = Field(default=0.9, ge=0.0, le=1.0)
    max_tokens: int = Field(default=800, ge=1, le=4096)

def chat(messages, **kwargs):
    return client.chat.completions.create(messages=messages, **kwargs)

@app.get("/health")
def health():
    return {"ok": True, "model": DEFAULT_MODEL, "base_url": OPENAI_BASE_URL}

@app.post("/complete")
def complete(req: CompleteReq):
    sys_prompt = "You are a precise code generator. Return only code with no surrounding prose."
    messages = [
        {"role":"system","content": sys_prompt},
        {"role":"user","content": req.prompt.strip()},
    ]
    rsp = chat(
        model=req.model,
        messages=messages,
        temperature=req.temperature,
        top_p=req.top_p,
        max_tokens=req.max_tokens,
        n=req.n,
        stop=stops_for(req.language)
    )
    return {
        "code": rsp.choices[0].message.content,
        "usage": getattr(rsp, "usage", None)._asdict() if hasattr(getattr(rsp, "usage", None), "_asdict") else None
    }

@app.post("/infill")
def infill(req: InfillReq):
    user = f"""Fill in the missing code between the given prefix and suffix.
Language: {req.language}
Rules:
- Return ONLY the missing code.
- Do not repeat the prefix or suffix.
- Keep style consistent with the prefix.
---
[BEGIN PREFIX]
{req.prefix}
[END PREFIX]

[BEGIN SUFFIX]
{req.suffix}
[END SUFFIX]
"""
    messages = [
        {"role":"system","content":"You are a code completion engine that emits only code."},
        {"role":"user","content": user},
    ]
    rsp = chat(
        model=req.model,
        messages=messages,
        temperature=req.temperature,
        top_p=req.top_p,
        max_tokens=req.max_tokens,
        stop=stops_for(req.language)
    )
    return {"code": rsp.choices[0].message.content}

@app.post("/refactor")
def refactor(req: RefactorReq):
    user = f"""You will refactor the following {req.language} code according to the instructions.
Return ONLY the full updated code, no commentary.

Instructions:
{req.instructions}

Code:
```{req.language}
{req.source}
```"""
    messages = [
        {"role":"system","content":"You are a senior code transformation assistant. Output only code."},
        {"role":"user","content": user},
    ]
    rsp = chat(
        model=req.model,
        messages=messages,
        temperature=req.temperature,
        top_p=req.top_p,
        max_tokens=req.max_tokens,
        stop=stops_for(req.language)
    )
    return {"code": rsp.choices[0].message.content}
