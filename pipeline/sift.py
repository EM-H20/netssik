"""이상한 이름 거르기. Claude Haiku가 질문·이름 한 쌍씩 고르고, 사람이 먼저 매긴 표와 견준다."""
import json, sys, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from ask import claude
H = Path(__file__).parent
ASK = "AI에게 한 질문과, AI 답에 나온 이름이 있다. 이 이름이 질문이 찾는 '종류'의 것인지 고른다. 추천이 옳은지, 유명한지는 보지 않는다. 종류만 본다."
KINDS = {"fit": "질문이 찾는 종류의 것 하나를 가리키는 이름이다. 예: 드라마를 물었는데 드라마 제목, 산을 물었는데 산 이름",
         "other": "질문이 찾는 종류가 아니다. 예: 드라마를 물었는데 방송국이나 볼 수 있는 앱, 운동을 물었는데 병원, 행사를 물었는데 건물",
         "phrase": "이름이 아니라 방법이나 조언을 풀어 쓴 말이다. 예: 물을 자주 마시기, 주 3회 이상 하기"}
SCHEMA = {"type": "object", "properties": {"choice": {"enum": list(KINDS)}}, "required": ["choice"]}
def sift(q, n):
    return claude(f"{ASK}\n\n고를 수 있는 값:\n{json.dumps(KINDS, ensure_ascii=False)}\n\n판정할 글:\n질문: {q}\n이름: {n}", SCHEMA, "claude-haiku-5-5")["choice"]
def many(pairs, workers=10):
    with ThreadPoolExecutor(workers) as p: return list(p.map(lambda x: sift(*x), pairs))
if __name__ == "__main__":
    L = json.loads((H / (sys.argv[1] if len(sys.argv) > 1 else "data/labels.json")).read_text()); t = time.time(); got = many([(x["q"], x["n"]) for x in L])
    bad = [(x, g) for x, g in zip(L, got) if x["label"] == "bad"]; ok = [(x, g) for x, g in zip(L, got) if x["label"] == "ok"]
    print("| 이상한 이름 걸러냄", sum(g != "fit" for _, g in bad), "/", len(bad), "| 멀쩡한 이름 통과", sum(g == "fit" for _, g in ok), "/", len(ok), "|", round(time.time() - t), "초")
    for x, g in bad + ok:
        if (g == "fit") == (x["label"] == "bad"): print("  틀림", x["label"], g, x["q"], "→", x["n"])
    for x, g in zip(L, got):
        if x["label"] == "?": print("  애매", g, x["q"], "→", x["n"])
