import requests
import json
import re

OLLAMA_URL   = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3"


def generate_fix(code: str, language: str, bugs: list, model: str = OLLAMA_MODEL) -> dict:
    selected_model = model or OLLAMA_MODEL
    fixed_code  = _get_fixed_code(code, language, bugs, selected_model)
    explanation = _get_explanation(code, fixed_code, language, bugs, selected_model)
    changes     = _diff_changes(bugs)

    return {
        "fixed_code":  fixed_code,
        "explanation": explanation,
        "changes":     changes,
        "model":       selected_model
    }


def _ask_ollama(prompt: str, model: str = OLLAMA_MODEL) -> str:
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": model, "prompt": prompt,
                  "stream": False, "options": {"temperature": 0.1}},
            timeout=180
        )
        if response.status_code == 200:
            return response.json().get("response", "").strip()
    except Exception as e:
        print(f"[Ollama Error] Could not connect to Ollama using model '{model}': {e}")
        return ""
    return ""


def _get_fixed_code(code: str, language: str, bugs: list, model: str) -> str:
    bug_list = "\n".join(f"- {b.get('type')}: {b.get('message')}" for b in bugs)
    prompt = f"""You are a {language} developer. Fix all bugs in this code.
Reply with ONLY the fixed code. No explanation, no markdown, no code fences. Just the raw fixed code.

Bugs:
{bug_list}

Code to fix:
{code}

Fixed code:"""

    result = _ask_ollama(prompt, model)
    if "```" in result:
        parts = result.split("```")
        for p in parts:
            p = p.strip()
            p = re.sub(r'^(python|java|c\+\+|cpp|c)\s*\n?', '', p, flags=re.IGNORECASE).strip()
            if p:
                return p
    return result if result else code


def _get_explanation(original: str, fixed: str, language: str, bugs: list, model: str) -> str:
    bug_list = "\n".join(f"- {b.get('type')}: {b.get('message')}" for b in bugs)
    prompt = f"""In 2-3 sentences, explain what bugs were in this {language} code and how they were fixed.
Be concise and clear.

Bugs found:
{bug_list}

Reply with plain text only, no JSON, no markdown."""

    result = _ask_ollama(prompt, model)
    return result if result else f"Fixed {len(bugs)} bug(s): {bug_list}"


def _diff_changes(bugs: list) -> list:
    return [f"Line {b.get('line', '?')}: Fixed {b.get('type')} — {b.get('message', '')[:60]}"
            for b in bugs]