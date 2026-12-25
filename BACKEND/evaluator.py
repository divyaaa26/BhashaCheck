import re

from sentence_transformers import SentenceTransformer

model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

LANGUAGES = {
    "en": {"name": "English", "range": ("a", "z")},
    "hi": {"name": "Hindi", "range": ("\u0900", "\u097F")},
    "mr": {"name": "Marathi", "range": ("\u0900", "\u097F")},
    "bn": {"name": "Bengali", "range": ("\u0980", "\u09FF")},
    "ta": {"name": "Tamil", "range": ("\u0B80", "\u0BFF")},
    "te": {"name": "Telugu", "range": ("\u0C00", "\u0C7F")},
    "kn": {"name": "Kannada", "range": ("\u0C80", "\u0CFF")},
}

WEIGHTS = {
    "accuracy": 0.4,
    "relevance": 0.2,
    "consistency": 0.2,
    "language": 0.1,
    "numbers": 0.1,
}


def similarity(a, b):
    vectors = model.encode([a, b], normalize_embeddings=True)
    score = float(vectors[0] @ vectors[1])
    return round(max(0.0, min(score, 1.0)) * 100, 1)


def language_score(text, code):
    low, high = LANGUAGES[code]["range"]
    letters = [c for c in text.lower() if c.isalpha()]
    if not letters:
        return 0.0
    matched = sum(low <= c <= high for c in letters)
    return round(matched / len(letters) * 100, 1)


def extract_numbers(text):
    # int() also reads Indian-script digits, e.g. १९४७ -> 1947
    return {int(n) for n in re.findall(r"\d+", text.replace(",", ""))}


def numbers_score(answer, reference):
    expected = extract_numbers(reference)
    if not expected:
        return None
    found = extract_numbers(answer)
    return round(len(expected & found) / len(expected) * 100, 1)


def verdict(overall, scores):
    if overall < 50:
        return "Unreliable"
    wrong_numbers = scores["numbers"] is not None and scores["numbers"] < 100
    wrong_language = scores["language"] < 70
    if overall < 70 or wrong_numbers or wrong_language:
        return "Needs review"
    return "Reliable"


def evaluate(question, answers, reference=""):
    results = {}
    for code, answer in answers.items():
        others = [text for c, text in answers.items() if c != code]
        consistency = None
        if others:
            consistency = round(
                sum(similarity(answer, o) for o in others) / len(others), 1
            )

        scores = {
            "accuracy": similarity(answer, reference) if reference else None,
            "relevance": similarity(question, answer),
            "consistency": consistency,
            "language": language_score(answer, code),
            "numbers": numbers_score(answer, reference) if reference else None,
        }

        used = {k: v for k, v in scores.items() if v is not None}
        overall = round(
            sum(v * WEIGHTS[k] for k, v in used.items())
            / sum(WEIGHTS[k] for k in used),
            1,
        )

        results[code] = {
            "language_name": LANGUAGES[code]["name"],
            "scores": scores,
            "overall": overall,
            "verdict": verdict(overall, scores),
        }

    average = round(sum(r["overall"] for r in results.values()) / len(results), 1)
    return {"average": average, "results": results}