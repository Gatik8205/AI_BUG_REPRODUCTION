import subprocess
import tempfile
import os
import time

# Map language → (docker image, file extension, run command template)
LANGUAGE_CONFIG = {
    "python": {
        "image":   "python:3.11-alpine",
        "ext":     ".py",
        "cmd":     ["python", "/code/main.py"],
    },
    "java": {
        "image":   "eclipse-temurin:17-alpine",
        "ext":     ".java",
        "cmd":     ["sh", "-c", "cp /code/Main.java /tmp/ && cd /tmp && javac Main.java && java Main"],
    },
    "c++": {
    "image":   "gcc:latest",
    "ext":     ".cpp",
    "cmd":     ["sh", "-c", "cp /code/main.cpp /tmp/ && cd /tmp && g++ main.cpp -o main && chmod +x main && ./main"],
},
    "cpp": {
        "image":   "gcc:latest",
        "ext":     ".cpp",
        "cmd":     ["sh", "-c", "cp /code/main.cpp /tmp/ && cd /tmp && g++ main.cpp -o main && chmod +x main && ./main"],
},
    "c": {
        "image":   "gcc:latest",
        "ext":     ".c",
        "cmd":     ["sh", "-c", "cp /code/main.c /tmp/ && cd /tmp && gcc main.c -o main && chmod +x main && ./main"],
},
}

TIMEOUT_SECONDS = 10
MEMORY_LIMIT    = "128m"   # 128 MB RAM cap
CPU_LIMIT       = "0.5"    # half a CPU core


def run_in_sandbox(code: str, language: str) -> dict:
    """
    Writes the code to a temp file, mounts it into a Docker container
    with strict resource limits, runs it, and returns the output.

    Falls back to direct subprocess execution if Docker is not available
    (development mode — NEVER use fallback in production).
    """
    config = LANGUAGE_CONFIG.get(language)
    if not config:
        return {
            "stdout":          "",
            "stderr":          f"Unsupported language: {language}",
            "exit_code":       -1,
            "execution_time_ms": 0,
            "timed_out":       False
        }

    # Write code to a temp file
    with tempfile.TemporaryDirectory() as tmpdir:
        filename = "main" + config["ext"]
        code_path = os.path.join(tmpdir, filename)
        with open(code_path, "w") as f:
            f.write(code)

        # Check if Docker is available
        docker_available = _check_docker()

        start = time.time()
        if docker_available:
            result = _run_docker(tmpdir, config, language)
        else:
            # ⚠ DEV ONLY fallback — remove in production
            result = _run_local_fallback(code_path, config)
        elapsed = int((time.time() - start) * 1000)

    result["execution_time_ms"] = elapsed
    return result


def _check_docker() -> bool:
    try:
        subprocess.run(["docker", "info"],
                       capture_output=True, timeout=3)
        return True
    except Exception:
        return False


def _run_docker(tmpdir: str, config: dict, language: str) -> dict:
    """Run code inside a Docker container with resource limits."""
    docker_cmd = [
        "docker", "run",
        "--rm",                          # auto-remove container after exit
        "--network", "none",             # no internet access
        "--memory", MEMORY_LIMIT,        # RAM limit
        "--cpus",   CPU_LIMIT,           # CPU limit
        "--read-only",                   # read-only filesystem
        "--tmpfs", "/tmp:size=50m,exec",      # small writable tmp
        "-v", f"{tmpdir}:/code:ro",      # mount code read-only
        config["image"],
    ] + config["cmd"]

    try:
        proc = subprocess.run(
            docker_cmd,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS
        )
        return {
            "stdout":    proc.stdout,
            "stderr":    proc.stderr,
            "exit_code": proc.returncode,
            "timed_out": False
        }
    except subprocess.TimeoutExpired:
        return {
            "stdout":    "",
            "stderr":    f"Execution timed out after {TIMEOUT_SECONDS}s.",
            "exit_code": -1,
            "timed_out": True
        }
    except Exception as e:
        return {
            "stdout":    "",
            "stderr":    f"Docker error: {str(e)}",
            "exit_code": -1,
            "timed_out": False
        }


def _run_local_fallback(code_path: str, config: dict) -> dict:
    """
    ⚠ DEV ONLY — runs code directly on the host without sandboxing.
    Only used when Docker is not running (e.g., first-time setup).
    """
    # Only support Python locally for safety
    if not code_path.endswith(".py"):
        return {
            "stdout":    "",
            "stderr":    "Docker not available. Only Python can run in fallback mode.",
            "exit_code": -1,
            "timed_out": False
        }
    try:
        proc = subprocess.run(
            ["python", code_path],
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS
        )
        return {
            "stdout":    proc.stdout,
            "stderr":    proc.stderr,
            "exit_code": proc.returncode,
            "timed_out": False
        }
    except subprocess.TimeoutExpired:
        return {
            "stdout": "", "stderr": "Timed out.", "exit_code": -1, "timed_out": True
        }
