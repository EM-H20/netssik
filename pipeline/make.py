"""자동 출제. 거른 이름(labeled.json) → 겹치는 질문 넷 → 답이 하나인지(GenRank 답 기준) → 상식으로도 하나인지(Claude) → 답 모르는 Claude가 풀기."""
import json, random, re, sys
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path
from ask import claude
from sift_all import load
H = Path(__file__).parent; now = load(); Q = json.loads((H / "data/labeled.json").read_text())
norm = lambda s: re.sub(r"[^0-9a-z가-힣]", "", s.lower())
def same(a, b): a, b = norm(a), norm(b); return a == b or (min(len(a), len(b)) >= 2 and (a in b or b in a))
CARD = {"type": "object", "required": ["rows"], "properties": {"rows": {"type": "array", "items": {"type": "object", "required": ["name", "card"], "properties": {"name": {"type": "string"}, "card": {"type": "string"}}}}}}
def hides(n, q): return any(n[i:i + 2] in q and " " not in n[i:i + 2] for i in range(len(n) - 1))
def cards(q):
    """질문과 글자가 겹치는 이름만 Claude가 본다. 답을 드러내는 낱말은 떼고, 뗄 수 없으면 빈칸(못 씀)."""
    w = [n["short"] for n in q["names"] if n["known"] == 2 and hides(n["short"], q["text"])]
    if not w: return q
    a = claude("""낱말 묶기 퍼즐의 카드 이름을 정한다. 푸는 사람은 질문을 모른다. 카드에 질문의 종류를 뜻하는 낱말이 그대로 있으면 답이 드러난다.
- 그런 낱말이 없으면(글자만 우연히 겹치면) name을 그대로 card에 쓴다. 예: 전원주택 질문의 원주 → 원주
- 있으면 그 낱말을 뗀다. 떼고도 사람들이 실제로 그렇게 불러서 바로 알아볼 때만 쓴다. 예: 치킨 질문의 교촌치킨 → 교촌
- 떼면 못 알아보거나 다른 뜻이 되면 card를 빈 문자열로 둔다. 예: 피자 질문의 피자헛 → 빈 문자열
""" + json.dumps({"question": q["text"], "names": w}, ensure_ascii=False), CARD, "claude-sonnet-5-6")["rows"]
    m = {r["name"]: r["card"].strip() for r in a}
    return {**q, "names": [{**n, "short": m.get(n["short"], "") if n["short"] in w else n["short"]} for n in q["names"] if n["short"] not in w or m.get(n["short"])]}
with ThreadPoolExecutor(10) as p: Q = dict(zip(Q, p.map(lambda q: cards(q) if q["public"] == 2 else q, Q.values())))
def pool(q):
    out = []
    for n in sorted(q["names"], key=lambda n: -now[q["id"]]["_v"].get(n["name"], 0)):
        if n["known"] == 2 and not any(same(n["short"], o["short"]) for o in out): out.append(n)
    return out
for s, z in now.items():
    v = {}
    for r in z["responses"]:
        for n in {e["name"] for e in r["entities"] if e["role"] == "answer"}: v[n] = v.get(n, 0) + 1
    z["_v"] = v; z["_t"] = norm(" ".join(r["response_text"] or "" for r in z["responses"])); z["_n"] = {norm(e["name"]) for r in z["responses"] for e in r["entities"]}
WEEK = "2026-12-27"  # 화면에 적는 측정 주. 다른 주 답만 있는 질문은 쓰지 않는다
P = {s: pool(q) for s, q in Q.items() if q["public"] == 2 and {r["week_start"] for r in now[s]["responses"]} == {WEEK}}; P = {s: p for s, p in P.items() if len(p) >= 4}
def hit(s, n): return norm(n["short"]) in now[s]["_t"] or norm(n["name"]) in now[s]["_n"]
def solve(fit, cap=2):
    """fit: 이름마다 들어갈 수 있는 묶음 번호들. 푸는 방법 수(cap에서 멈춤)."""
    F = sorted(fit, key=len); k = 0
    def go(i, c):
        nonlocal k
        if k >= cap: return
        if i == len(F): k += 1; return
        for g in F[i]:
            if c[g] < 4: c[g] += 1; go(i + 1, c); c[g] -= 1
    go(0, [0] * 4); return k
def near(a, b): x, y = ({norm(n["short"]) for n in P[s]} for s in (a, b)); return len(x & y) / min(len(x), len(y))
def table():
    """주제마다 이름 x 질문 표. 보통 사람이 그 이름을 그 질문의 답으로 받아들일지."""
    T = {}
    for s in P: T.setdefault(Q[s]["theme"], []).append(s)
    def one(ids):
        w = sorted({n["short"] for s in ids for n in P[s]})
        if len(ids) == 1: return {(n, ids[0]) for n in w}
        a = claude(RULE + json.dumps({"questions": dict(enumerate(Q[s]["text"] for s in ids)), "names": w}, ensure_ascii=False), FIT, "claude-sonnet-5-6")["rows"]
        got = {r["name"]: r["groups"] for r in a}; miss = [n for n in w if n not in got]
        if miss: print("표에서 빠진 이름", miss)
        return {(n, ids[g]) for n in w for g in got.get(n, range(len(ids))) if 0 <= g < len(ids)}
    with ThreadPoolExecutor(12) as p: return set().union(*p.map(one, T.values()))
def candidates(want, seed):
    r = random.Random(seed); ids = sorted(P); out = {}; M = table(); pairs = [(a, b) for a, b in combinations(ids, 2) if Q[a]["theme"] == Q[b]["theme"] or near(a, b)]; seen = 0; by = {}
    for a, b in pairs: by.setdefault(Q[a]["theme"], []).append((a, b))
    themes = sorted(by)
    for _ in range(60000):
        if len(out) >= want: break
        a, b = r.choice(by[r.choice(themes)]); c, d = r.choice(by[r.choice(themes)]) if r.random() < .5 else r.sample(ids, 2); g = [a, b, c, d]; key = tuple(sorted(g))
        if len(set(g)) < 4 or key in out or max(sum(Q[x]["theme"] == Q[y]["theme"] for y in g) for x in g) > 2: continue
        used, B = [], []
        for s in g:
            p = [n for n in P[s] if (n["short"], s) in M and not any(same(n["short"], u["short"]) for u in used)]
            if len(p) < 4: break
            x = r.sample(p, 4); used += x; B.append(x)
        if len(B) < 4: continue
        seen += 1; fit = [[i for i, s in enumerate(g) if i == j or hit(s, n) or (n["short"], s) in M] for j, x in enumerate(B) for n in x]; trap = sum(len(f) > 1 for f in fit)
        if trap >= 2 and solve(fit) == 1: out[key] = {"ids": g, "board": B, "trap": trap}
    print("본 판", seen); return list(out.values())
RULE = """퍼즐 검수자다. 이름마다 어울리는 질문 번호를 모두 고른다. 기준: 보통 사람 열 명에게 "이 질문의 답으로 이 이름이 괜찮냐"고 물으면 다섯 명 넘게 괜찮다고 할 때 고른다. 여러 개여도 되고 없으면 빈 목록이다. 이름마다 한 줄씩 빠짐없이 답한다.
"""
FIT = {"type": "object", "required": ["rows"], "properties": {"rows": {"type": "array", "items": {"type": "object", "required": ["name", "groups"], "properties": {"name": {"type": "string"}, "groups": {"type": "array", "items": {"type": "integer"}}}}}}}
def common(c):
    """상식으로 들어맞는 묶음을 더해 다시 센다."""
    w = [n["short"] for x in c["board"] for n in x]; q = [Q[s]["text"] for s in c["ids"]]
    a = claude(RULE + json.dumps({"questions": dict(enumerate(q)), "names": w}, ensure_ascii=False), FIT, "claude-sonnet-5-6")["rows"]
    m = {r["name"]: r["groups"] for r in a}; fit = [sorted({i // 4} | {g for g in m.get(n, []) if 0 <= g < 4}) for i, n in enumerate(w)]
    return {**c, "missing": sum(n not in m for n in w), "ways": solve(fit, 50), "loose": sum(len(f) > 1 for f in fit)}
SOL = {"type": "object", "required": ["groups"], "properties": {"groups": {"type": "array", "items": {"type": "array", "items": {"type": "string"}}}}}
def blind(c, k):
    w = [n["short"] for x in c["board"] for n in x]; random.Random(k).shuffle(w); true = [{n["short"] for n in x} for x in c["board"]]
    a = claude("낱말 16개를 넷씩 네 묶음으로 나눈다. 묶음마다 AI에게 한 추천 질문 하나의 답 네 개가 들어 있다. 무슨 질문인지는 모른다.\n" + ", ".join(w), SOL, "claude-sonnet-5-6", f"blind{k}")["groups"]
    return sum(set(g) in true for g in a)
if __name__ == "__main__":
    A = [[0]] * 4 + [[1]] * 4 + [[2]] * 4 + [[3]] * 4; assert hides("교촌치킨", "치킨 순위") and not hides("맘스터치", "치킨 순위"); assert solve(A) == 1 and solve([[0, 1]] + A[1:4] + [[0, 1]] + A[5:]) == 2 and solve([[0, 1]] + A[1:]) == 1
    print("쓸 수 있는 질문", len(P)); C = candidates(36, int(sys.argv[1]) if len(sys.argv) > 1 else 1); print("GenRank 기준 통과", len(C))
    with ThreadPoolExecutor(12) as p: C = list(p.map(common, C))
    ok = [c for c in C if c["ways"] == 1 and not c["missing"]]; print("상식으로도 답이 하나", len(ok), "| 나머지 푸는 방법 수", sorted(c["ways"] for c in C if c["ways"] != 1))
    with ThreadPoolExecutor(12) as p: S = list(p.map(lambda x: blind(*x), [(c, k) for c in ok for k in range(3)]))
    for i, c in enumerate(ok): c["solved"] = S[i * 3:i * 3 + 3]
    (H / f"out/made{sys.argv[1] if len(sys.argv) > 1 else 1}.json").write_text(json.dumps([{**c, "q": [Q[s]["text"] for s in c["ids"]], "board": [[n["short"] for n in x] for x in c["board"]]} for c in ok], ensure_ascii=False, indent=0))
    for c in ok: print("함정", c["trap"], "맞힌 묶음", c["solved"], *(f"\n    {Q[s]['text']} {[n['short'] for n in x]}" for s, x in zip(c["ids"], c["board"])))
