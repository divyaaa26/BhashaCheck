from pathlib import Path

from flask import Flask, jsonify, request

from database import get_history, init_db, save_evaluation
from evaluator import LANGUAGES, evaluate

FRONTEND = Path(__file__).parent.parent / "frontend"

app = Flask(__name__, static_folder=str(FRONTEND), static_url_path="")
init_db()


@app.get("/")
def home():
    if (FRONTEND / "index.html").exists():
        return app.send_static_file("index.html")
    return "BhashaCheck backend is running."


@app.get("/api/languages")
def languages():
    return jsonify({code: info["name"] for code, info in LANGUAGES.items()})


@app.post("/api/evaluate")
def run_evaluation():
    data = request.get_json(silent=True) or {}
    question = str(data.get("question", "")).strip()
    reference = str(data.get("reference", "")).strip()
    raw = data.get("answers")

    if not question or not isinstance(raw, dict):
        return jsonify({"error": "Question and answers are required."}), 400

    answers = {
        code: str(text).strip()
        for code, text in raw.items()
        if code in LANGUAGES and str(text).strip()
    }
    if not answers:
        return jsonify({"error": "Add at least one answer."}), 400

    result = evaluate(question, answers, reference)
    save_evaluation(question, result)
    return jsonify(result)


@app.get("/api/history")
def history():
    return jsonify(get_history())


if __name__ == "__main__":
    print("Starting BhashaCheck...")
    app.run(debug=True, port=5000)