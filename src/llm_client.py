import os
import re
import json
import urllib.request
import urllib.error

# When USE_MOCK is true, mock files under resources/mock_responses/ are used.
_MOCK_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "resources", "mock_responses"))
_USE_MOCK = os.environ.get("USE_MOCK", "false").lower() == "true"

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")
OLLAMA_MODEL = "gemma4:26b"

if _USE_MOCK:
    print("[llm_client] Running in mock mode.")

def _load_mock(name: str) -> str:
    path = os.path.join(_MOCK_DIR, name)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Mock file not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()

def call_llm(prompt: str, mock_name: str = None) -> str:
    """Calls Ollama local API or falls back to a mock file."""
    if _USE_MOCK:
        if not mock_name:
            raise ValueError("mock_name is required in mock mode")
        return _load_mock(mock_name)
    
    data = {
        "model": OLLAMA_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False
    }
    req = urllib.request.Request(OLLAMA_URL, data=json.dumps(data).encode("utf-8"), headers={"Content-Type": "application/json"})
    
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result.get("message", {}).get("content", "").strip()
    except urllib.error.URLError as e:
        print(f"[llm_client] Warning: Failed to connect to Ollama ({e}). Ensure ollama is running.")
        if mock_name:
            print("[llm_client] Falling back to mock file...")
            return _load_mock(mock_name)
        raise e

def ask_for_json(prompt: str, mock_name: str = "geometry.json") -> str:
    """Gets JSON from LLM and cleans up markdown blocks."""
    res = call_llm(prompt, mock_name=mock_name)
    if res.startswith("```json"):
        res = res.replace("```json", "", 1)
    if res.startswith("```"):
        res = res.replace("```", "", 1)
    if res.endswith("```"):
        res = res[:res.rfind("```")]
    return res.strip()

def is_mock_mode() -> bool:
    """Returns True when USE_MOCK is set (mock/offline mode)."""
    return _USE_MOCK

def ask_for_python_code(prompt: str, mock_name: str = "scene.py") -> str:
    """Gets Python code from LLM and cleans up markdown blocks."""
    res = call_llm(prompt, mock_name=mock_name)
    match = re.search(r"```python(.*)```", res, re.DOTALL)
    if match:
        return match.group(1).strip()
    match = re.search(r"```(.*)```", res, re.DOTALL)
    if match:
        return match.group(1).strip()
    return res.strip()
