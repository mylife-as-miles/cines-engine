import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from bodies import BODIES
REFS = Path("/home/user/cines-engine/ai-film/crownfall-runtime/prompts/refs")
for code, d in BODIES.items():
    p = next(REFS.glob(f"{code}_*.md"))
    old = p.read_text()
    title = d["title"] or old.splitlines()[0]
    log = old.split("## Take log", 1)[1].strip().splitlines() if "## Take log" in old else []
    while log and re.fullmatch(r"- [^:]*pass:\s*", log[-1]):
        log.pop()
    log = [l for l in log if l.strip()]
    log.append("- New look, first pass:")
    new = title + "\n\n" + d["body"].strip() + "\n\n## Take log\n\n" + "\n".join(log) + "\n"
    p.write_text(new)
    print(code, p.name, len(new))
