"""남은 이름에 화면용 짧은 이름, 아는 정도를 붙이고, 질문마다 주제와 대중성을 붙인다. Claude Sonnet, 질문 6개씩 한 번에."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from ask import claude
from sift_all import load
H = Path(__file__).parent
S = {"type": "object", "required": ["questions"], "properties": {"questions": {"type": "array", "items": {"type": "object", "required": ["id", "theme", "public", "names"], "properties": {
    "id": {"type": "string"}, "theme": {"type": "string"}, "public": {"type": "integer"}, "names": {"type": "array", "items": {"type": "object", "required": ["name", "short", "known"], "properties": {
        "name": {"type": "string"}, "short": {"type": "string"}, "known": {"type": "integer"}}}}}}}}}
ASK = """한국 20~40대가 푸는 낱말 묶기 퍼즐의 재료를 정리한다. 질문마다:
- theme: 주제를 한두 낱말로. 비슷한 주제끼리는 같은 말을 쓴다. 예: 산, 운동, 유튜브, 드라마, 소설, 게임, 동네, 요리, 업무 앱
- public: 그 분야에 관심 없는 사람도 답을 몇 개 떠올릴 수 있으면 2, 관심 있는 사람만이면 1, 업계 사람만이면 0
이름마다:
- short: 카드에 쓸 짧은 이름. 한국에서 흔히 부르는 한글 이름으로 8자 이내. 괄호 설명은 뺀다. 줄여서 뜻이 달라지면 원래 이름을 쓴다
- known: 길 가는 20~40대 열 명 중 일곱 명 넘게 들어 봤으면 2, 두 명에서 일곱 명이면 1, 그보다 적으면 0
name과 id는 받은 그대로 돌려준다. 이름을 빼거나 더하지 않는다.

"""
def main():
    now = load(); fit = {}; F = H / "data/labeled.json"; out = json.loads(F.read_text()) if F.exists() else {}
    for k, v in json.loads((H / "data/sifted.json").read_text()).items():
        if v == "fit": s, n = k.split("|", 1); fit.setdefault(s, []).append(n)
    ids = sorted(s for s in fit if len(fit[s]) >= 4 and s not in out); B = [ids[i:i + 6] for i in range(0, len(ids), 6)]
    themes = sorted({q["theme"] for q in out.values()} | {"외식 브랜드", "먹거리", "영화", "여행지"})
    def one(b): return claude(ASK + "이미 쓰는 theme(맞는 것이 있으면 그대로 쓴다): " + ", ".join(themes) + "\n\n" + json.dumps([{"id": s, "question": now[s]["question"]["text"], "names": fit[s]} for s in b], ensure_ascii=False), S, "claude-sonnet-5-6")["questions"]
    miss = 0
    with ThreadPoolExecutor(10) as p:
        for q in (q for r in p.map(one, B) for q in r):
            if q["id"] not in fit: miss += 1; continue
            keep = [n for n in q["names"] if n["name"] in fit[q["id"]]]; miss += len(fit[q["id"]]) - len(keep); out[q["id"]] = {**q, "text": now[q["id"]]["question"]["text"], "names": keep}
    F.write_text(json.dumps(out, ensure_ascii=False, indent=0)); print("새 질문", len(ids), "전체", len(out), "안 맞게 돌아온 것", miss)
    for q in (out[s] for s in ids if s in out):
        k = [n["short"] for n in q["names"] if n["known"] == 2]
        if q["public"] >= 1 and len(k) >= 4: print(q["theme"], q["public"], q["text"], k)
if __name__ == "__main__": main()
