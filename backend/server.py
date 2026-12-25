from flask import Flask, jsonify, request
from flask_cors import CORS

from chatbot import ask_gemini
from health_content import DISCLAIMER, answer_health_question, get_disease, list_diseases
from heart_model import (
    FEATURES,
    FEATURE_LABELS,
    load_metrics,
    predict_heart_disease,
    train_and_save,
)


app = Flask(__name__)
CORS(app)


@app.route("/")
def home():
    return jsonify(
        {
            "name": "FedShield AI Backend",
            "status": "running",
            "mode": "real-data educational health screening",
            "disclaimer": DISCLAIMER,
        }
    )


@app.route("/metrics")
def metrics():
    model_metrics = load_metrics()

    if model_metrics is None:
        return jsonify({"model_ready": False, "message": "Train the model with backend/train.py.", "disclaimer": DISCLAIMER})

    return jsonify({**model_metrics, "model_ready": True})


@app.route("/train/heart-disease", methods=["POST"])
def train_heart_disease():
    force_download = bool((request.json or {}).get("force_download", False))

    try:
        model_metrics = train_and_save(force_download=force_download)
        return jsonify({"ok": True, "metrics": model_metrics})
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/predict/heart-disease", methods=["POST"])
def predict_heart():
    try:
        result = predict_heart_disease(request.json or {})
        return jsonify(result)
    except ValueError as exc:
        return jsonify({"error": str(exc), "fields": FEATURE_LABELS}), 400
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/health/model-fields")
def model_fields():
    return jsonify(
        {
            "features": FEATURES,
            "labels": FEATURE_LABELS,
            "required": FEATURES,
            "disclaimer": DISCLAIMER,
        }
    )


@app.route("/health/diseases")
def diseases():
    return jsonify({"diseases": list_diseases(), "disclaimer": DISCLAIMER})


@app.route("/health/diseases/<slug>")
def disease_detail(slug):
    disease = get_disease(slug)

    if disease is None:
        return jsonify({"error": "Disease topic not found"}), 404

    return jsonify(disease)


@app.route("/health/ask", methods=["POST"])
def health_ask():
    question = (request.json or {}).get("question", "")
    return jsonify(answer_health_question(question))


@app.route("/chat", methods=["POST"])
def chat():
    data = request.json or {}
    question = data.get("question", "")
    source_backed_answer = answer_health_question(question)

    if source_backed_answer.get("sources"):
        return jsonify(source_backed_answer)

    return jsonify({"answer": ask_gemini(question), "disclaimer": DISCLAIMER})


if __name__ == "__main__":
    app.run(debug=False)
