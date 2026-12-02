from flask import Blueprint, jsonify
import requests

models_bp = Blueprint("models", __name__)

OLLAMA_TAGS_URL = "http://localhost:11434/api/tags"
DEFAULT_MODELS  = ["llama3", "codellama", "deepseek-coder", "qwen2.5-coder", "mistral"]

@models_bp.route("/models", methods=["GET"])
def list_models():
    """
    Queries Ollama to discover installed models.
    Returns list of model names and Ollama connection status.
    """
    try:
        response = requests.get(OLLAMA_TAGS_URL, timeout=3)
        if response.status_code == 200:
            data = response.json()
            raw_models = data.get("models", [])
            model_names = [m.get("name") for m in raw_models if m.get("name")]
            
            cleaned_names = [m.split(":")[0] if ":" in m else m for m in model_names]
            unique_models = list(dict.fromkeys(cleaned_names))
            
            if not unique_models:
                unique_models = DEFAULT_MODELS

            return jsonify({
                "ollama_online": True,
                "models": unique_models,
                "raw_models": model_names,
                "default": unique_models[0]
            }), 200

    except Exception:
        pass

    return jsonify({
        "ollama_online": False,
        "models": DEFAULT_MODELS,
        "raw_models": DEFAULT_MODELS,
        "default": DEFAULT_MODELS[0]
    }), 200
