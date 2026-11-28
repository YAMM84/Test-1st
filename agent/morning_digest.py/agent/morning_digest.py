import json
import os
import sys
import urllib.request
import urllib.error
from datetime import datetime, timezone, timedelta

API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    print("GEMINI_API_KEY が設定されていません")
    sys.exit(1)

MODEL = "gemini-3.5-flash"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

JST = timezone(timedelta(hours=9))
today = datetime.now(JST).strftime("%Y-%m-%d")

PROMPT = f"""今日（{today}）のAIに関する重要なニュースを3件、Web検索で調べて、日本語で要約してください。
各ニュースは「見出し」と「3行以内の要約」で書いてください。最後に「今日の一言」として、学習者への短いコメントを1行添えてください。"""

def call_gemini(use_search: bool) -> str:
    body = {"contents": [{"parts": [{"text": PROMPT}]}]}
    if use_search:
        body["tools"] = [{"google_search": {}}]
    req = urllib.request.Request(
        URL,
        data=json.dumps(body).encode("utf-8"),
        method="POST",
    )
    req.add_header("Content-Type", "application/json")
    req.add_header("x-goog-api-key", API_KEY)
    with urllib.request.urlopen(req, timeout=120) as res:
        data = json.loads(res.read().decode("utf-8"))
    return data["candidates"][0]["content"]["parts"][0]["text"]

try:
    text = call_gemini(use_search=True)
except urllib.error.HTTPError:
    text = call_gemini(use_search=False)

os.makedirs("agent/digests", exist_ok=True)
path = f"agent/digests/{today}.md"
with open(path, "w", encoding="utf-8") as f:
    f.write(f"# AIニュース要約 {today}\n\n{text}\n")
print(f"wrote {path}")
