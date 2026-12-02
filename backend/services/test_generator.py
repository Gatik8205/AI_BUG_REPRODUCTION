import requests
import json

OLLAMA_URL   = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3"

FRAMEWORK_MAP = {
    "python": "pytest",
    "java":   "JUnit 5",
    "c++":    "Google Test",
    "cpp":    "Google Test",
}


def generate_tests(code: str, language: str, model: str = OLLAMA_MODEL) -> dict:
    """
    Generates unit tests for the submitted code using specified LLM model.
    Falls back to a template if Ollama is not running.
    """
    selected_model = model or OLLAMA_MODEL
    framework = FRAMEWORK_MAP.get(language, "pytest")
    prompt    = _build_prompt(code, language, framework)

    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": selected_model, "prompt": prompt, "stream": False,
                  "options": {"temperature": 0.3}},
            timeout=180
        )
        if response.status_code == 200:
            raw = response.json().get("response", "")
            tests = _extract_code(raw)
            return {"tests": tests, "framework": framework, "model": selected_model}
        else:
            return _fallback_tests(language, framework)

    except requests.exceptions.ConnectionError:
        return _fallback_tests(language, framework)
    except Exception as e:
        return {"tests": f"# Error: {e}", "framework": framework}


def _build_prompt(code: str, language: str, framework: str) -> str:
    return f"""You are an expert {language} developer.
Write comprehensive {framework} unit tests for the following code.
Cover: normal cases, edge cases, and error conditions.
Return ONLY the test code with no explanation.

CODE TO TEST:
```{language}
{code}
```"""


def _extract_code(raw: str) -> str:
    """Strip markdown fences from the LLM response."""
    raw = raw.strip()
    lines = raw.split("\n")
    if lines[0].startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip() == "```":
        lines = lines[:-1]
    return "\n".join(lines)


def _fallback_tests(language: str, framework: str) -> dict:
    templates = {
        "python": """# Generated test template (Ollama not running)
import pytest

def test_example():
    # TODO: replace with actual function calls
    result = None
    assert result is not None

def test_edge_case():
    # TODO: test boundary conditions
    pass
""",
        "java": """// Generated test template (Ollama not running)
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class MainTest {
    @Test
    void testExample() {
        // TODO: replace with actual method calls
        assertNotNull(null);
    }
}
""",
        "c++": """// Generated test template (Ollama not running)
#include <gtest/gtest.h>

TEST(MainTest, BasicAssertions) {
    // TODO: replace with actual method calls
    EXPECT_EQ(1, 1);
}
""",
        "cpp": """// Generated test template (Ollama not running)
#include <gtest/gtest.h>

TEST(MainTest, BasicAssertions) {
    // TODO: replace with actual method calls
    EXPECT_EQ(1, 1);
}
""",
        "c": """// Generated test template (Ollama not running)
#include <assert.h>

void test_example() {
    // TODO: replace with actual function calls
    assert(1 == 1);
}

int main() {
    test_example();
    return 0;
}
""",
    }
    return {
        "tests":     templates.get(language, "// Tests not available for this language"),
        "framework": framework
    }
