"""refresh.renew 확인: python3 test_refresh.py"""
import copy
from refresh import renew
N = [[f"가{g}나{i}" for i in range(4)] for g in range(4)]
B = {"week": "2026-12-27", "sets": [{"q": f"질문{g}", "slug": f"s{g}", "names": [{"n": n, "as": [n + " 본점"], "ai": 2, "also": {}} for n in N[g]]} for g in range(4)]}
def R(week="2027-01-03", drop=None, extra=()):
    def names(g, k): return [n + (" 본점" if k else "") for n in N[g] if n != drop] + [n for t, n in extra if t == g and k == 0]
    return {f"s{g}": {"responses": [{"week_start": week, "response_text": "", "entities": [{"name": n, "role": "answer"} for n in names(g, k)]} for k in range(3)]} for g in range(4)}
b, ok, w = renew(B, R(extra=[(1, N[0][0])])); assert ok and w == b["week"] == "2027-01-03" and b["sets"][0]["names"][0]["ai"] == 3 and b["sets"][0]["names"][0]["also"] == {"s1": 1}, (ok, w)
assert B["week"] == "2026-12-27" and B["sets"][0]["names"][0]["ai"] == 2, "받은 판을 바꾸면 안 된다"
assert renew(B, R("2026-12-27"))[1:] == (False, "새 주가 아니다")
assert renew(B, R(drop=N[2][1]))[2] == "새 답에 없는 이름: " + N[2][1]
assert renew(B, R(extra=[(1, N[0][0]), (0, N[1][0])]))[2] == "답이 둘 이상이다"
assert renew(B, {})[2] == "답이 비어 있다"
r = copy.deepcopy(R()); r["s3"]["responses"][0]["week_start"] = "2026-12-27"; assert renew(B, r)[2] == "질문마다 측정 주가 다르다"
print("통과")
