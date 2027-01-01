"""boards.json의 판들로 첫 화면, 판마다 한 쪽(/3/), 질문마다 한 쪽(/q/…/), sitemap.xml, 404.html을 만든다."""
import json, random, re, shutil, time
from html import escape as E
from pathlib import Path
H = Path(__file__).parent; O = H.parent; B = json.loads((O / "boards.json").read_text()); T = (H / "puzzle_template.html").read_text()
SITE = "https://em-h20.github.io/netssik/"; GR = "https://www.genrank.com/ko-kr/q/"; CSS = re.search(r"<style>.*?</style>", T, re.S)[0]; ICON = re.search(r'<link rel="icon".*?>\n(<link.*?>\n)+', T, re.S)[0]
FACTS = json.loads((O / "facts.json").read_text())
# 만드는 날의 오늘 판(한국 날짜). 첫 HTML은 이 날짜로 적고, 열면 스크립트가 그날에 맞춘다. 공개 첫날에는 어제 판이 없어 둘째 날로 친다
TODAY = max(1, int((time.time() + 9 * 3600) // 86400) - 20819) % len(B); assert time.gmtime(20819 * 86400)[:3] == (2027, 1, 1)
for i, b in enumerate(B, 1):
    w = [n["n"] for g in b["sets"] for n in g["names"]]; assert len(b["sets"]) == 4 and len(set(w)) == 16, f"{i}번 판의 이름이 16개가 아니거나 겹친다"
assert len({g["slug"] for b in B for g in b["sets"]}) == 4 * len(B), "판끼리 질문이 겹친다"
DATA = json.dumps([{**b, "sets": [{**g, "names": [{k: v for k, v in n.items() if k != "as"} for n in g["names"]]} for g in b["sets"]]} for b in B], ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
def day(w): y, m, d = map(int, w.split("-")); return f"{y}년 {m}월 {d}일"
def mixed(i): w = [n["n"] for g in B[i - 1]["sets"] for n in g["names"]]; random.Random(i).shuffle(w); return w
def meta(title, desc, path, img):
    return f'''<meta name="description" content="{E(desc)}"><link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="넷씩"><meta property="og:locale" content="ko_KR"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}og/{img}.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">'''
def game(n):
    """n번 판의 쪽. 0이면 첫 화면이고, 스크립트가 오늘의 판으로 바꾼다."""
    i = n or TODAY + 1; b = B[i - 1]; w = mixed(i); root = "../" if n else "./"
    title = f"넷씩 {n}번 판: {w[0]}, {w[1]}, {w[2]}, {w[3]}…" if n else "넷씩: AI가 답한 이름을 넷씩 묶는 하루 한 판 퍼즐"
    desc = f"{', '.join(w[:6])}… AI가 네 가지 질문에 답한 이름 16개를 같은 질문끼리 네 개씩 묶는 퍼즐이에요." if n else "AI에게 네 가지를 물었더니 나온 이름 16개를 같은 질문끼리 네 개씩 묶어요. 가입 없이 바로 풀고, 매일 자정에 새 판이 나와요."
    hint = '<details id="hint"><summary>힌트로 질문 네 개 보기</summary><ul>' + "".join(f'<li><a href="{GR}{g["slug"]}" target="_blank" rel="noopener">{E(g["q"])}</a></li>' for g in b["sets"]) + '</ul><p class="hint">질문을 누르면 GenRank.com에 정답이 나와요.</p></details>'
    about = f'''<section class="about"><h3>푸는 방법</h3><p>이름 16개는 AI가 네 가지 질문에 답한 이름이에요. 같은 질문의 답 같은 이름 네 개를 고르고 묶기를 누르세요. 네 번 틀리면 끝나요. 두 질문에 모두 나온 이름이 함정이에요.</p>
<h3>이름은 어디서 왔나요</h3><p>GenRank.com은 같은 질문을 여러 AI에게 하고 답을 모아요. 그 답에 나온 이름으로 판을 만들어요. ‘AI 5곳’은 그 이름을 답한 AI의 수예요.</p>'''
    if not n: about += "<details class=\"fold\"><summary>판마다 나오는 이름</summary><ul class=\"plain\">" + "".join(f'<li><a href="./{k}/">{k}번 판</a>: {E(", ".join(mixed(k)[:5]))}…</li>' for k in range(1, len(B) + 1)) + "</ul></details>"
    s = T
    for k, v in {"<!--TITLE-->": E(title), "<!--META-->": meta(title, desc, f"{n}/" if n else "", n or "main"), "<!--NO-->": f"{i}번", "<!--TILES-->": "".join(f'<div class="tile" style="--n:4.6">{E(x)}</div>' for x in w), "<!--HINT-->": hint,
                 "<!--LIST-->": "".join(f'<li><a href="{root}{k}/">{k}</a></li>' for k in range(1, len(B) + 1)), "<!--YESTERDAY-->": "" if n else yesterday(), "<!--FOUND-->": "" if n else found(), "<!--ABOUT-->": about + "</section>", "<!--WEEK-->": day(b["week"]), "/*PAGE*/": str(n), "/*BOARDS*/": DATA}.items():
        assert k in s, k; s = s.replace(k, v)
    return s
ARROW = '<svg viewBox="0 0 16 16" role="img" aria-label="GenRank.com에서 보기"><path d="M5 3h8v8M13 3 3 13"/></svg>'
def card(n): return " ".join(t[:3] + "<wbr>" + t[3:] if re.fullmatch("[가-힣]{6}", t) else E(t) for t in n.split(" "))
def tiles(g): return '<div class="four">' + "".join(f'<div class="tile" style="--n:{max(3.6, min(5, max(3 if len(t) == 6 else len(t) for t in n["n"].split())))}">{card(n["n"])}<small>AI {n["ai"]}곳</small></div>' for n in g["names"]) + "</div>"
def yesterday():
    i = (TODAY - 1) % len(B); S = B[i]["sets"]; trap = [n["n"] for g in S for n in g["names"] if n["also"]]
    return f'''<section class="sec" id="yday"><h2>어제 판 정답</h2><p class="hint"><span id="yn">{i + 1}</span>번 판이에요. 숫자는 그 이름을 답한 AI의 수예요. <span id="yme"></span></p>
<div class="mini" id="ykey">''' + "".join(f'<div class="set" style="--c:var(--c{c});--e:var(--e{c})"><a href="{GR}{g["slug"]}" target="_blank" rel="noopener"><span>{E(g["q"])}</span>{ARROW}</a>{tiles(g)}</div>' for c, g in enumerate(S)) + f'</div><p id="ytrap">{E("두 질문에 모두 나온 함정: " + ", ".join(trap) if trap else "")}</p><a id="ygo" class="go" href="./{i + 1}/">어제 판 풀어 보기</a></section>'
def found(every=False):
    F = FACTS; L = F["facts"] if every else F["facts"][:3]
    return '<section class="sec" id="found"><h2>AI 답을 세어 보니</h2>' + f'<p class="hint">{day(F["week"])} 주에 여섯 AI가 모두 이름을 댄 질문 {F["asked"]}개를 셌어요. 모두가 함께 댄 이름이 있는 질문은 {F["agree"]}개뿐이었어요.</p>' + "".join(f'<div class="fact" style="--c:var(--c{c});--e:var(--e{c})"><b>{E(x["head"])}</b><ul class="pips">' + "".join(f'<li>{E(a)}<span aria-hidden="true">{"<i class=on></i>" * k}{"<i></i>" * (6 - k)}</span>AI {k}곳</li>' for a, k in x["rows"]) + f'</ul><p>{E(x["body"])}</p><a href="{GR}{x["slug"]}" target="_blank" rel="noopener">“{E(x["q"])}” AI의 답 보기</a></div>' for c, x in enumerate(L)) + ("" if every else '<a class="go" href="./found/">어떻게 셌는지 보기</a>') + "</section>"
def shell(title, head, body): return f'<!DOCTYPE html>\n<html lang="ko"><head><meta charset="utf-8"><title>{E(title)}</title>\n<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0b5a49">\n{head}\n{ICON}{CSS}</head><body><main>\n{body}\n</main></body></html>\n'
LOGO = '<header><span class="logo" aria-hidden="true">' + "".join(f'<i style="--c:var(--c{c})"></i>' for c in range(4)) + '</span><a href="{r}" style="font:400 40px/1 var(--fat);text-decoration:none">넷씩</a></header>'
Q = {g["slug"]: (i, c, g, b) for i, b in enumerate(B, 1) for c, g in enumerate(b["sets"])}
def question(slug):
    i, c, g, b = Q[slug]; names = [n["n"] for n in g["names"]]; title = f"{g['q']} AI의 답: {', '.join(names)}"
    both = [(n["n"], t, k) for n in g["names"] for t, k in n["also"].items()] + [(n["n"], t["slug"], n["ai"]) for t in b["sets"] for n in t["names"] if slug in n["also"]]
    body = LOGO.format(r="../../") + f'''
<h2 style="margin-top:24px">{E(g["q"])}</h2><p style="text-wrap:balance">이 질문에 AI가 답한 이름 가운데 {i}번 판에 쓴 네 개예요.</p>
<div class="set" id="board" style="--c:var(--c{c});--e:var(--e{c})">{tiles(g)}</div>
<p><a href="{GR}{slug}">GenRank.com에서 AI의 답 모두 보기</a></p>''' + ("<h3>다른 질문에도 나온 이름</h3><ul class=\"plain\">" + "".join(f'<li><b>{E(n)}</b>: <a href="../{t}/">{E(Q[t][2]["q"])}</a>에도 AI {k}곳</li>' for n, t, k in both) + "</ul>" if both else "") + f'''
<p class="row" style="margin-top:24px"><a class="main" style="padding:17px;border-radius:12px;text-align:center;text-decoration:none;font-weight:800" href="../../{i}/">{i}번 판 풀기</a></p>
<footer>출처: <a href="{GR}{slug}">GenRank.com</a>, {day(b["week"])} 주에 측정했어요. 여러 AI의 답에 나온 이름이에요. 품질 순위는 아니에요.</footer>'''
    return shell(title + " | 넷씩", meta(title, f"“{g['q']}”라고 AI에게 물었더니 " + ", ".join(f"{n['n']}(AI {n['ai']}곳)" for n in g["names"]) + " 같은 이름이 나왔어요.", f"q/{slug}/", i), body)
def put(p, s): p = O / p; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s)
shutil.rmtree(O / "q", ignore_errors=True); put("index.html", game(0))
for n in range(1, len(B) + 1): put(f"{n}/index.html", game(n))
for s in Q: put(f"q/{s}/index.html", question(s))
put("found/index.html", shell("AI 여섯 곳의 답을 세어 보니 | 넷씩", meta("AI 여섯 곳의 답을 세어 보니", FACTS["facts"][0]["head"] + ". " + FACTS["facts"][1]["head"] + ".", "found/", "main"), LOGO.format(r="../") + found(True) + f'''
<section class="about"><h3>어떻게 셌나요</h3><p>{day(FACTS["week"])} 주에 GenRank.com이 여섯 AI에게 똑같이 물은 질문 가운데, 여섯 곳이 모두 이름을 하나 이상 댄 {FACTS["asked"]}개를 썼어요. 이름을 대지 않은 AI가 있는 질문은 뺐어요.</p><p>표기가 조금 다른 이름까지 같은 이름으로 치면 {FACTS["agree"]}개가 {FACTS["agree_loose"]}개로 늘어요. 많이 나왔다고 더 좋은 것은 아니에요. 새 주에는 답이 바뀔 수 있어요.</p></section>
<p class="row" style="margin-top:24px"><a class="main" style="padding:17px;border-radius:12px;text-align:center;text-decoration:none;font-weight:800" href="../">오늘의 판 풀기</a></p>
<footer>출처: <a href="https://www.genrank.com/ko-kr">GenRank.com</a>, {day(FACTS["week"])} 주에 측정했어요. 품질 순위는 아니에요.</footer>'''))
put("404.html", shell("없는 쪽이에요 | 넷씩", '<meta name="robots" content="noindex">', LOGO.format(r="/netssik/") + '<h2 style="margin-top:24px">찾는 판이 없어요</h2><p>주소가 바뀌었거나 아직 나오지 않은 판이에요.</p><p><a href="/netssik/">오늘의 판 풀기</a></p>'))
urls = ["", "found/", *(f"{n}/" for n in range(1, len(B) + 1)), *(f"q/{s}/" for s in Q)]
put("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
miss = [n for n in ["main", *range(1, len(B) + 1)] if not (O / f"og/{n}.png").exists()]; print("판", len(B), "| 쪽", len(urls), "| 공유 그림 없음", miss)
