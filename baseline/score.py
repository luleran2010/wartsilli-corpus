"""Score answers in eval/results/<name>.jsonl against eval/questions.jsonl.

Per question:
  check      deterministic check from the question's `check` block (strings / numbers within tolerance)
  retrieval  share of the expected source files among the retrieved chunks
  citation   share of the expected source files cited in the answer
  trap       answer cites a known trap file (outdated / incomplete source)
  judge      optional LLM grade 0-2 against the reference answer (--judge)

    python baseline/score.py rag_baseline
    python baseline/score.py rag_baseline --judge
"""
import argparse, json, re, sys
from collections import defaultdict
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).parent))
from common import ROOT, load_cfg, chat

NUM = re.compile(r"(\d{1,3}(?:[ ,]\d{3})+|\d+(?:\.\d+)?)\s*(million|mt|kt|thousand)?", re.I)
SCALE = {"million": 1e6, "mt": 1e6, "kt": 1e3, "thousand": 1e3}


def numbers(text):
    out = []
    for m in NUM.finditer(text):
        v = float(m.group(1).replace(",", "").replace(" ", ""))
        out.append(v * SCALE.get((m.group(2) or "").lower(), 1))
    return out


def run_check(check, answer):
    a, low, fails = answer, answer.lower(), []
    fails += [f"missing '{s}'" for s in check.get("all", []) if s.lower() not in low]
    if check.get("any") and not any(s.lower() in low for s in check["any"]):
        fails.append(f"none of {check['any']}")
    for g in check.get("groups", []):
        if not any(s.lower() in low for s in g):
            fails.append(f"none of {g}")
    fails += [f"contains '{s}'" for s in check.get("none", []) if s.lower() in low]
    found = numbers(a)
    for n in check.get("numbers", []):
        if not any(abs(x - n["value"]) <= n["value"] * n["tol_pct"] / 100 for x in found):
            fails.append(f"no number within {n['tol_pct']}% of {n['value']:,.0f}")
    return not fails, fails


def cited_files(answer, files):
    low = answer.lower().replace("\\", "/")
    return {f for f in files if f.lower() in low or Path(f).name.lower() in low}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name"); ap.add_argument("--judge", action="store_true"); ap.add_argument("--questions", default="eval/questions.jsonl")
    a = ap.parse_args()
    qs = {q["id"]: q for q in map(json.loads, (ROOT / a.questions).read_text(encoding="utf-8").splitlines()) if q}
    res = [json.loads(l) for l in (ROOT / f"eval/results/{a.name}.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    files = [str(p.relative_to(ROOT / "corpus")).replace("\\", "/") for p in (ROOT / "corpus").rglob("*") if p.is_file()]
    cfg = load_cfg() if a.judge else None
    jt = Template((ROOT / "prompts/judge.md").read_text(encoding="utf-8")) if a.judge else None
    rows = []
    for r in res:
        q = qs[r["id"]]
        src = set(q["sources"]); traps = set(q.get("traps", []))
        ok, why = run_check(q["check"], r["answer"])
        cited = cited_files(r["answer"], files)
        got = {x["file"] for x in r["retrieved"]}
        row = {"id": q["id"], "type": q["type"], "check": ok, "why": why,
               "retrieval": round(len(src & got) / len(src), 2) if src else 1.0,
               "citation": round(len(src & cited) / len(src), 2) if src else (1.0 if not cited else 0.0),
               "trap": sorted(traps & cited)}
        if a.judge:
            g = json.loads(chat(cfg, jt.substitute(question=q["question"], reference=q.get("answer", "(see rubric)"),
                                                     rubric="; ".join(q.get("rubric", [])) or "none", answer=r["answer"]),
                                model=cfg["judge_model"], fmt="json"))
            row["judge"], row["judge_reason"] = g.get("score"), g.get("reason")
        rows.append(row)

    print(f"\n{'id':4} {'type':18} {'check':6} {'retr':5} {'cite':5} {'judge':5}  notes")
    for x in rows:
        notes = "; ".join(x["why"][:2]) + (f"  TRAP: {', '.join(x['trap'])}" if x["trap"] else "")
        print(f"{x['id']:4} {x['type']:18} {'PASS' if x['check'] else 'fail':6} {x['retrieval']:<5} {x['citation']:<5} "
              f"{str(x.get('judge', '-')):5}  {notes}")
    n = len(rows)
    summary = {"name": a.name, "questions": n, "check_pass": sum(x["check"] for x in rows),
               "retrieval_recall": round(sum(x["retrieval"] for x in rows) / n, 2),
               "citation_recall": round(sum(x["citation"] for x in rows) / n, 2),
               "trap_citations": sum(bool(x["trap"]) for x in rows)}
    if a.judge:
        summary["judge_mean"] = round(sum(x["judge"] or 0 for x in rows) / n, 2)
    by_type = defaultdict(list)
    for x in rows:
        by_type[x["type"]].append(x["check"])
    summary["by_type"] = {t: f"{sum(v)}/{len(v)}" for t, v in by_type.items()}
    print("\n" + json.dumps(summary, indent=1))
    (ROOT / f"eval/results/{a.name}.score.json").write_text(json.dumps({"summary": summary, "rows": rows}, indent=2,
                                                                       ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
