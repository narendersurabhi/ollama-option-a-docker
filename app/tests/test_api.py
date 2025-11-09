import os
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

# Import the FastAPI app
import app.main as appmod

client = TestClient(appmod.app)

class DummyChoiceMsg:
    def __init__(self, content):
        self.content = content

class DummyChoice:
    def __init__(self, content):
        self.message = DummyChoiceMsg(content)

class DummyResponse:
    def __init__(self, content):
        self.choices = [DummyChoice(content)]
        self.usage = None

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data.get("ok") is True
    assert "model" in data

@patch("app.main.OpenAI")
def test_complete_mocks_llm(mock_openai):
    # Mock the chat.completions.create call to return a known snippet
    instance = mock_openai.return_value
    instance.chat.completions.create.return_value = DummyResponse("def foo():\n    return 42\n")

    payload = {
        "language": "python",
        "prompt": "Write a simple function foo() that returns 42.",
        "max_tokens": 64,
        "model": "qwen2.5-coder:7b",
    }
    r = client.post("/complete", json=payload)
    assert r.status_code == 200, r.text
    code = r.json().get("code", "")
    assert "return 42" in code

@patch("app.main.OpenAI")
def test_infill_mocks_llm(mock_openai):
    instance = mock_openai.return_value
    instance.chat.completions.create.return_value = DummyResponse("return a + b")

    payload = {
        "language": "python",
        "prefix": "def add(a, b):\n    ",
        "suffix": "\n",
        "max_tokens": 64,
    }
    r = client.post("/infill", json=payload)
    assert r.status_code == 200
    assert "return a + b" in r.json().get("code", "")

@patch("app.main.OpenAI")
def test_refactor_mocks_llm(mock_openai):
    instance = mock_openai.return_value
    # Pretend the model refactors code to add type hints
    instance.chat.completions.create.return_value = DummyResponse(
        "def greet(name: str) -> str:\n    return f'Hello, {name}'\n"
    )

    payload = {
        "language": "python",
        "source": "def greet(name):\n    return 'Hello, ' + name\n",
        "instructions": "Add Python type hints and use f-strings.",
        "max_tokens": 128,
    }
    r = client.post("/refactor", json=payload)
    assert r.status_code == 200
    code = r.json().get("code", "")
    assert "-> str" in code
    assert "f'Hello, {name}'" in code
