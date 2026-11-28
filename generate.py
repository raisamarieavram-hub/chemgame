import json, os, re, datetime, urllib.request

today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
MODEL = "gemini-2.5-flash"

PROMPT = f"""Create today's puzzle ({today}) for a daily chemistry game for European Baccalaureate (EB) students.
Follow the official EB Chemistry syllabus (S4-S7): atomic structure, periodic table, bonding, organic chemistry,
biochemistry, kinetics, equilibrium, acids/bases, redox, thermochemistry. Use only facts you are certain are correct.
Make exactly 10 'Name a/an ...' questions, level 1 (broad, everyday, e.g. 'type of macromolecule') rising to
level 10 (fundamental/niche, e.g. 'subatomic particle', 'quantum number'). Vary the topics.
Each question has 4-8 correct answers; 'p' is points 1-10: 1 = very common answer, 10 = rare answer.
'n' lists accepted spellings/synonyms in lowercase. 'info' is a one-sentence explanation.
Return ONLY JSON: {{"date":"{today}","questions":[{{"level":1,"topic":"","q":"","answers":[{{"n":[""],"p":1}}],"info":""}}]}}"""

url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
body = json.dumps({"contents": [{"parts": [{"text": PROMPT}]}],
                   "generationConfig": {"responseMimeType": "application/json"}}).encode()
headers = {"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]}

for attempt in range(3):
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request(url, body, headers), timeout=120))
        txt = r["candidates"][0]["content"]["parts"][0]["text"]
        d = json.loads(re.sub(r"^```(json)?|```$", "", txt.strip()).strip())
        assert len(d["questions"]) == 10
        for q in d["questions"]:
            assert q["q"] and len(q["answers"]) >= 3 and all(a["n"] for a in q["answers"])
        break
    except Exception as e:
        print("retry:", e)
else:
    raise SystemExit("generation failed")

os.makedirs("puzzles", exist_ok=True)
json.dump(d, open(f"puzzles/{today}.json", "w"), ensure_ascii=False, indent=1)
