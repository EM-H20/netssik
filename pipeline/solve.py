"""이름 맞추기와 답이 하나인지 세기. 출제(make.py)와 매주 갱신(refresh.py)이 같이 쓴다."""
import re
norm = lambda s: re.sub(r"[^0-9a-z가-힣]", "", s.lower())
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
