import json
from urllib.request import Request, urlopen

payload = {
    "question": "When did India become independent?",
    "reference": "India became independent in 1947.",
    "answers": {
        "en": "India gained independence in 1947.",
        "hi": "भारत 1947 में स्वतंत्र हुआ।",
        "mr": "भारत १९५० मध्ये स्वतंत्र झाला.",
    },
}

req = Request(
    "http://127.0.0.1:5000/api/evaluate",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
with urlopen(req) as response:
    print(json.dumps(json.load(response), indent=2))