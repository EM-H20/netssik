"""질문 slug의 주간 답을 data/answers에 받아 둔다. 사용: fetch.py list <카테고리> | fetch.py get <주> <slug>..."""
import json, sys, time, urllib.request
from pathlib import Path
HERE = Path(__file__).parent
KEY = next(l.split("=", 1)[1].strip().strip('"') for l in (HERE.parent / ".env").read_text().splitlines() if l.startswith("GENRANK_API_KEY="))


def api(path):
    q = urllib.request.Request("https://www.genrank.com/api/v2" + path, headers={"Authorization": "Bearer " + KEY, "User-Agent": "Mozilla/5.0"})
    time.sleep(2.1)  # 분당 30회 한도
    return json.load(urllib.request.urlopen(q, timeout=20))


if __name__ == "__main__":
    if sys.argv[1] == "list":
        for c in sys.argv[2:]:
            d = api(f"/categories/{c}/questions?language=ko")
            for q in d.get("questions") or d.get("data") or []:
                print(c, q.get("slug"), "|", q.get("text"))
    else:
        for s in sys.argv[3:]:
            f = HERE / "data/answers" / f"{s}__{sys.argv[2]}.json"
            if not f.exists():
                f.write_text(json.dumps(api(f"/questions/{s}/results?week={sys.argv[2]}&language=ko"), ensure_ascii=False))
            print(f.name)
