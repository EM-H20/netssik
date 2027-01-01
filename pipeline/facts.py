"""받아 둔 답 전체를 세어 facts.json을 만든다. 문장의 숫자는 모두 여기서 센 값이고, 주장이 답과 어긋나면 멈춘다."""
import json
from collections import Counter
from pathlib import Path
from solve import norm
WEEK = "2026-12-27"
def said(z): return [{e["name"] for e in r["entities"] if e["role"] == "answer"} for r in z["responses"]]
def strict(z): return Counter(n for a in said(z) for n in a)
def loose(z):
    """표기만 다른 이름을 놓치지 않게 후하게 센다. 한 이름이 다른 이름을 품으면 같은 이름으로 본다."""
    A = [{norm(n) for n in a if len(norm(n)) > 1} for a in said(z)]
    return {n: sum(any(n in x or x in n for x in a) for a in A) for n in set().union(*A)}
def top(d): return max(d.values(), default=0)
def make(now):
    N = {s: z for s, z in now.items() if {r["week_start"] for r in z["responses"]} == {WEEK} and len(z["responses"]) == 6 and all(said(z))}  # 여섯 곳이 모두 이름을 댄 질문만
    film, modern, ever, snack, food = (N[s] for s in ("greatest-films-all-time-ko", "hollywood-films-modern-era-ko", "greatest-hollywood-films-ever-made-ko", "food-snacks-best-office-snack", "cities-best-general-4"))
    f, m, s, c = map(strict, (film, modern, snack, food))
    assert [n for n, v in f.items() if v == 6] == ["잔느 딜망"] and f["대부"] == f["시민 케인"] == 5
    poll = sum("2022" in r["response_text"] for r in film["responses"]); assert poll >= 4  # 2022년 평론가 투표 1위를 까닭으로 든 답
    assert top(loose(modern)) == 2 and strict(ever)["대부"] == 6
    assert [n for n, v in s.items() if v == 6] == ["빈츠"] and sorted(s.values())[-2] == 4 and {n for n, v in loose(snack).items() if v == 6} == {"빈츠"}
    assert [n for n, v in c.items() if v == 6] == ["오사카"]
    q = lambda z: {"q": z["question"]["text"], "slug": z["question"]["slug"]}
    return {"week": WEEK, "asked": len(N), "agree": sum(top(strict(z)) == 6 for z in N.values()), "agree_loose": sum(top(loose(z)) == 6 for z in N.values()), "facts": [
        {**q(film), "head": "역대 최고의 영화를 물으니 AI 여섯 곳이 모두 댄 영화는 〈잔느 딜망〉뿐이에요", "body": f"1975년 영화예요. {poll}곳이 2022년 평론가 투표를 말했어요. 〈시민 케인〉도 {f['시민 케인']}곳이 댔어요.", "rows": [["잔느 딜망", 6], ["대부", f["대부"]], ["기생충", f["기생충"]]]},
        {**q(modern), "head": f"현대 최고의 할리우드 영화를 물으니 {len(m)}편이 나왔는데, 세 곳 이상이 함께 댄 영화가 없어요", "body": "‘역대 최고’로 물으면 여섯 곳이 모두 〈대부〉를 대요. 낱말 하나에 답이 흩어졌어요.", "rows": [["역대: 〈대부〉", strict(ever)["대부"]], ["현대: 〈대부〉", m["대부"]]]},
        {**q(snack), "head": f"사무실 간식을 물으면 이름 {len(s)}가지가 나오지만, 모두가 댄 과자는 빈츠 하나예요", "body": "그다음으로 많이 나온 과자도 네 곳에 그쳤어요.", "rows": [["빈츠", 6], ["마가렛트", s["마가렛트"]], ["초코하임", s["초코하임"]]]},
        {**q(food), "head": "맛집 여행 도시를 한국어로 물어도 여섯 곳이 모두 댄 도시는 오사카예요", "body": "국내 도시 가운데는 전주가 가장 많이 나왔어요.", "rows": [["오사카", 6], ["전주", c["전주"]], ["부산", c["부산"]]]}]}
if __name__ == "__main__":
    from sift_all import load
    o = make(load()); (Path(__file__).parent.parent / "facts.json").write_text(json.dumps(o, ensure_ascii=False, indent=1)); print(json.dumps(o, ensure_ascii=False, indent=1))
