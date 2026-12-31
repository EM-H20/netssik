"""새 질문의 최신 답을 data/new.json에 더한다. 답은 질문 하나당 하루 한도(1,000)에서 1회씩 빠진다.
more.py some <slug>...  |  more.py all  (음식·여행·영화 분야 전부, 최대 400개)"""
import json, sys, urllib.error
from pathlib import Path
from fetch import api
from sift_all import load
H = Path(__file__).parent; F = H / "data/new.json"; LIST = H / "data/new_questions.json"
CATS = """services-restaurant-brands products-food places-dining places-cafes places-travel places-cities places-travel-countries places-travel-beaches
places-travel-attractions places-travel-parks places-accommodations services-travel content-film content-film-korean content-film-hollywood content-film-japanese""".split()
def get(slugs):
    d = json.loads(F.read_text()) if F.exists() else {}; old = load(); todo = [s for s in dict.fromkeys(slugs) if s not in d and s not in old]
    for i in range(0, len(todo), 50):
        for z in api("/questions/results?language=ko&slugs=" + ",".join(todo[i:i + 50]))["results"]: d[z["question"]["slug"]] = z
        F.write_text(json.dumps(d, ensure_ascii=False)); print("받음", len(d), flush=True)
def main(a):
    if a[0] == "some": return get(a[1:])
    L = json.loads(LIST.read_text()) if LIST.exists() else {}
    for k in CATS:
        if k not in L: L[k] = [(q["slug"], q["text"]) for q in api(f"/categories/{k}/questions?language=ko&limit=100")["questions"]]; LIST.write_text(json.dumps(L, ensure_ascii=False)); print(k, len(L[k]), flush=True)
    s = list(dict.fromkeys(s for k in CATS for s, _ in L[k])); print("질문", len(s), "중 앞에서 400개까지"); get(s[:400])
if __name__ == "__main__":
    try: main(sys.argv[1:])
    except urllib.error.HTTPError as e: print(e.code, e.read().decode()[:400]); sys.exit(1)
