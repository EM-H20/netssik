"""boards.json의 판들을 puzzle_template.html에 넣어 index.html을 만든다."""
import json
from pathlib import Path
H = Path(__file__).parent; B = json.loads((H.parent / "boards.json").read_text()); N = [n["n"] for b in B for g in b["sets"] for n in g["names"]]
for i, b in enumerate(B, 1):
    w = [n["n"] for g in b["sets"] for n in g["names"]]; assert len(b["sets"]) == 4 and len(set(w)) == 16, f"{i}번 판의 이름이 16개가 아니거나 겹친다"
assert len({g["slug"] for b in B for g in b["sets"]}) == 4 * len(B), "판끼리 질문이 겹친다"
(H.parent / "index.html").write_text((H / "puzzle_template.html").read_text().replace("/*BOARDS*/", json.dumps(B, ensure_ascii=False).replace("<", "\\u003c"))); print("index.html", len(B), "판")
