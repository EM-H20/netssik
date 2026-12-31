"""받아 둔 질문의 모든 이름을 거른다. 캐시가 있어 여러 번 나눠 돌려도 된다. 55초에서 멈춘다."""
import json, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from sift import sift
H = Path(__file__).parent; F = H / "data/sifted.json"; t = time.time()
def load():
    """처음 받은 질문(two.json)과 나중에 받은 질문(new.json)을 합친다."""
    o, n = H / "data/two.json", H / "data/new.json"; return (json.loads(o.read_text())["now"] if o.exists() else {}) | (json.loads(n.read_text()) if n.exists() else {})
def names(z): return Counter(n for r in z["responses"] for n in {e["name"] for e in r["entities"] if e["role"] == "answer"})
def run():
    now = load(); done = json.loads(F.read_text()) if F.exists() else {}
    todo = [(s, z["question"]["text"], n) for s, z in now.items() for n, v in names(z).items() if v >= 2 and f"{s}|{n}" not in done]
    def one(x):
        if time.time() - t > 55: return None
        try: return f"{x[0]}|{x[2]}", sift(x[1], x[2])
        except Exception as e: return "err", str(e)[:100]
    with ThreadPoolExecutor(12) as p: got = [g for g in p.map(one, todo) if g]
    err = [g for g in got if g[0] == "err"]; done |= dict(g for g in got if g[0] != "err"); F.write_text(json.dumps(done, ensure_ascii=False))
    print("거른 이름", len(done), "/ 남음", len(todo) - len(got) + len(err), "오류", len(err), err[:1])
if __name__ == "__main__": run()
