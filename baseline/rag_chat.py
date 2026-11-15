"""Naive multi-turn RAG baseline for the chat scenarios (eval/chat_scenarios.jsonl).

Same retrieval as baseline/rag_baseline.py. Per turn it retrieves with the current message plus the previous user
message (a common naive way to keep context), and puts the conversation so far into the prompt. No tools, no
fact references, no citation check - it shows how far plain retrieval gets in a conversation.

    python baseline/rag_chat.py                  # -> eval/results/rag_chat.chat.jsonl
    python baseline/rag_chat.py --only CS01 CS03
    python baseline/rag_chat.py --mock           # no Ollama
Then: python baseline/score_chat.py rag_chat
"""
import argparse, json, sys, time
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).parent))
from common import ROOT, load_cfg, chat
from rag_baseline import build_index, retrieve


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rag_chat"); ap.add_argument("--top-k", type=int)
    ap.add_argument("--only", nargs="*"); ap.add_argument("--scenarios", default="eval/chat_scenarios.jsonl")
    ap.add_argument("--mock", action="store_true")
    a = ap.parse_args()
    cfg = load_cfg()
    k = a.top_k or cfg["top_k"]
    tmpl = Template((ROOT / "prompts/baseline_chat.md").read_text(encoding="utf-8"))
    index = build_index(cfg, a.mock)
    scen = [json.loads(l) for l in (ROOT / a.scenarios).read_text(encoding="utf-8").splitlines() if l.strip()]
    out = ROOT / f"eval/results/{a.name}{'_mock' if a.mock else ''}.chat.jsonl"
    results = []
    for s in scen:
        if a.only and s["id"] not in a.only:
            continue
        history, turns = [], []
        for i, t in enumerate(s["turns"]):
            t0 = time.time()
            query = t["user"] if i == 0 else s["turns"][i - 1]["user"] + "\n" + t["user"]
            hits = retrieve(cfg, index, query, k, a.mock)
            context = "\n\n---\n\n".join(c for _, c, _ in hits)
            conv = "\n\n".join(f"USER: {u}\nASSISTANT: {r}" for u, r in history) or "(none)"
            answer = hits[0][1] if a.mock else chat(cfg, tmpl.substitute(context=context, history=conv, message=t["user"]))
            history.append((t["user"], answer))
            turns.append({"answer": answer, "retrieved": [{"file": f, "score": round(sc, 3)} for f, _, sc in hits],
                          "seconds": round(time.time() - t0, 1)})
            print(f"{s['id']}.{i + 1}: {turns[-1]['seconds']}s, top file {hits[0][0]}")
        results.append({"id": s["id"], "turns": turns})
    if a.only and out.exists():
        keep = [json.loads(l) for l in out.read_text(encoding="utf-8").splitlines() if l.strip()]
        done = {r["id"] for r in results}
        results = sorted([r for r in keep if r["id"] not in done] + results, key=lambda r: r["id"])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in results), encoding="utf-8")
    print(f"answers -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
