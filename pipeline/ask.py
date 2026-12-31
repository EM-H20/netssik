"""Claude를 부르고 답을 저장해 둔다. 같은 물음은 다시 부르지 않는다."""
import hashlib, json, subprocess, tempfile
from pathlib import Path

CACHE = Path(__file__).parent / "data" / "cache"


def _cached(key, make):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (hashlib.sha256(key.encode()).hexdigest()[:24] + ".json")
    if f.exists():
        return json.loads(f.read_text())
    value = make()
    f.write_text(json.dumps(value, ensure_ascii=False))
    return value


def claude(prompt, schema, model, tag=""):
    # ponytail: 로컬 Claude CLI를 쓴다. 배포할 때는 Anthropic SDK로 바꾼다.
    def run():
        cmd = ["claude", "-p", "--model", model, "--tools", "", "--setting-sources", "", "--strict-mcp-config",
               "--no-session-persistence", "--system-prompt", "지시한 형식으로만 답한다.",
               "--output-format", "json", "--json-schema", json.dumps(schema)]
        for _ in range(2):
            p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=90, cwd=tempfile.gettempdir())
            try:
                out = json.loads(p.stdout)["structured_output"]
                if out:
                    return out
            except (ValueError, KeyError):
                pass
        raise RuntimeError(f"{model} 응답 실패: {p.stderr[:200]} {p.stdout[:200]}")
    return _cached(json.dumps([model, prompt, schema, tag], ensure_ascii=False), run)
