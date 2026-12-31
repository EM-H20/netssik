"""새 주의 답이 나오면 판마다 "AI n곳"과 측정 주를 새로 적는다. GitHub Actions가 매주 돌린다. Claude는 쓰지 않는다.
새 답에서 이름이 하나라도 빠졌거나 답이 둘 이상이 된 판은 지난 답을 그대로 둔다."""
import json
from pathlib import Path
from solve import norm, solve
F = Path(__file__).parent.parent / "boards.json"
def renew(b, R):
    """판 하나를 새 답 R(slug → 결과)로 다시 센다. (판, 바뀌었는지, 까닭)을 돌려준다."""
    ids = [g["slug"] for g in b["sets"]]; weeks = {r["week_start"] for s in ids for r in R.get(s, {}).get("responses", [])}
    if any(not R.get(s, {}).get("responses") for s in ids): return b, False, "답이 비어 있다"
    if len(weeks) != 1: return b, False, "질문마다 측정 주가 다르다"
    w = weeks.pop()
    if w <= b["week"]: return b, False, "새 주가 아니다"
    said = {s: [{norm(e["name"]) for e in r["entities"] if e["role"] == "answer"} for r in R[s]["responses"]] for s in ids}
    text = {s: norm(" ".join(r["response_text"] or "" for r in R[s]["responses"])) for s in ids}
    def ai(s, n): full = {norm(x) for x in [n["n"], *n["as"]]}; return sum(bool(full & a) for a in said[s])
    sets = [{**g, "names": [{**n, "ai": ai(g["slug"], n), "also": {t: ai(t, n) for t in ids if t != g["slug"] and ai(t, n)}} for n in g["names"]]} for g in b["sets"]]
    gone = [n["n"] for g in sets for n in g["names"] if not n["ai"]]
    if gone: return b, False, "새 답에 없는 이름: " + ", ".join(gone)
    fit = [[j for j, t in enumerate(ids) if j == i or t in n["also"] or norm(n["n"]) in text[t]] for i, g in enumerate(sets) for n in g["names"]]
    return ({**b, "week": w, "sets": sets}, True, w) if solve(fit) == 1 else (b, False, "답이 둘 이상이다")
if __name__ == "__main__":
    from fetch import api
    B = json.loads(F.read_text()); S = [g["slug"] for b in B for g in b["sets"]]; R = {}
    for i in range(0, len(S), 50): R |= {z["question"]["slug"]: z for z in api("/questions/results?language=ko&slugs=" + ",".join(S[i:i + 50]))["results"]}
    out = [renew(b, R) for b in B]
    for i, (_, ok, why) in enumerate(out, 1): print(i, "갱신" if ok else "그대로", why)
    F.write_text(json.dumps([b for b, _, _ in out], ensure_ascii=False, indent=1)); print("갱신한 판", sum(ok for _, ok, _ in out), "/", len(B))
