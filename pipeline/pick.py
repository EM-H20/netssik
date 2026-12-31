"""made*.json에서 이미 나온 판과도, 서로도 질문이 안 겹치는 판을 골라 boards.json 뒤에 덧붙인다. 앞 판의 번호는 바뀌지 않는다."""
import json, random
from pathlib import Path
import make
from refresh import renew
H = Path(__file__).parent; F = H.parent / "boards.json"; old = json.loads(F.read_text()) if F.exists() else []
C = [c for f in sorted((H / "out").glob("made[0-9]*.json")) for c in json.loads(f.read_text()) if min(c["solved"]) == 4]  # 정답을 모르는 Claude가 세 번 다 푼 판만
def choose(C, used, tries=3000):
    # ponytail: 무작위 순서로 담아 보고 가장 많이 담긴 것을 쓴다. 최댓값이라는 보장은 없다.
    r, best = random.Random(5), []; C = [c for c in C if not used & set(c["ids"])]
    for _ in range(tries):
        got, u = [], set(used)
        for c in r.sample(C, len(C)):
            if not u & set(c["ids"]): got.append(c); u |= set(c["ids"])
        if (len(got), sum(c["trap"] for c in got)) > (len(best), sum(c["trap"] for c in best)): best = got
    return best
def board(c):
    """판의 숫자는 매주 갱신과 같은 방법(refresh.renew)으로 센다. as는 답에 나온 원래 이름들이다."""
    def full(n): return sorted({m["name"] for s in c["ids"] for m in make.Q[s]["names"] if make.norm(m["short"]) == make.norm(n)})
    b, ok, why = renew({"week": "", "sets": [{"q": make.Q[s]["text"], "slug": s, "names": [{"n": n, "as": full(n), "ai": 0, "also": {}} for n in x]} for s, x in zip(c["ids"], c["board"])]}, make.now)
    assert ok and b["week"] == make.WEEK and all(n["ai"] >= 2 for g in b["sets"] for n in g["names"]), (why, b); return b
if __name__ == "__main__":
    a = [{"ids": [1, 2], "trap": 1}, {"ids": [2, 3], "trap": 9}, {"ids": [3, 4], "trap": 1}]; assert len(choose(a, set(), 50)) == 2 and choose(a, {2, 3}, 5) == []
    new = [board(c) for c in choose(C, {g["slug"] for b in old for g in b["sets"]})]; F.write_text(json.dumps(old + new, ensure_ascii=False, indent=1)); print("후보", len(C), "| 새 판", len(new), "| 모두", len(old + new))
    for b in new: print([(g["q"], [n["n"] for n in g["names"]]) for g in b["sets"]])
