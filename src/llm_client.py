import os
import re
import anthropic

# When ANTHROPIC_API_KEY is set, real API is used.
# Otherwise, mock files under resources/mock_responses/ are used.
_MOCK_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "resources", "mock_responses"))
_USE_MOCK = not os.environ.get("ANTHROPIC_API_KEY")

if _USE_MOCK:
    print("[llm_client] ANTHROPIC_API_KEY not set — running in mock mode.")
else:
    _client = anthropic.Anthropic()


def _load_mock(name: str) -> str:
    path = os.path.join(_MOCK_DIR, name)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Mock file not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()


def call_llm(prompt: str, mock_name: str = None) -> str:
    """Calls Claude API or falls back to a mock file."""
    if _USE_MOCK:
        if not mock_name:
            raise ValueError("mock_name is required in mock mode")
        return _load_mock(mock_name)
    message = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text.strip()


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
    """Returns True when no ANTHROPIC_API_KEY is set (mock/offline mode)."""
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
