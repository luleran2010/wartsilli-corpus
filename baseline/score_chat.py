"""Score multi-turn chat runs in eval/results/<name>.chat.jsonl against eval/chat_scenarios.jsonl.

Expected result format (one line per scenario, turns in the scenario's order):

    {"id": "CS01", "turns": [{"answer": "...", "retrieved": [{"file": "..."}], "citation_ok": true}, ...]}

`retrieved` = all evidence sources the system used for that turn (tool calls, retrieved chunks).
`citation_ok` is optional: the system's own citation report for the final answer (Kompass `done.ok`).

Per turn:
  check      deterministic check from the turn's `check` block (same rules as baseline/score.py)
  retrieval  share of expected sources among the retrieved files
  citation   share of expected sources cited in the answer text
  trap       answer cites a trap file
  judge      optional LLM grade 0-2 against the reference answer and the behaviour rubric (--judge)
A scenario passes when every turn passes its check and no turn cites a trap.

    python baseline/score_chat.py rag_chat
    python baseline/score_chat.py rag_chat --judge
"""
import argparse, json, sys
from collections import defaultdict
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).parent))
from common import ROOT, load_cfg, chat
from score import run_check, cited_files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name"); ap.add_argument("--judge", action="store_true")
    ap.add_argument("--scenarios", default="eval/chat_scenarios.jsonl")
    a = ap.parse_args()
    scen = {s["id"]: s for s in map(json.loads, (ROOT / a.scenarios).read_text(encoding="utf-8").splitlines()) if s}
    res = [json.loads(l) for l in (ROOT / f"eval/results/{a.name}.chat.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    files = [str(p.relative_to(ROOT / "corpus")).replace("\\", "/") for p in (ROOT / "corpus").rglob("*") if p.is_file()]
    cfg = load_cfg() if a.judge else None
    jt = Template((ROOT / "prompts/judge.md").read_text(encoding="utf-8")) if a.judge else None

    rows, scen_rows = [], []
    for r in res:
        s = scen[r["id"]]
        if len(r["turns"]) != len(s["turns"]):
            print(f"WARNING {s['id']}: {len(r['turns'])} answered turns, scenario has {len(s['turns'])}")
        trows = []
        for i, (t, got) in enumerate(zip(s["turns"], r["turns"]), 1):
            src, traps = set(t["sources"]), set(t.get("traps", []))
            ok, why = run_check(t["check"], got["answer"])
            cited = cited_files(got["answer"], files)
            retrieved = {x["file"] for x in got.get("retrieved", [])}
            row = {"id": f"{s['id']}.{i}", "scenario": s["id"], "check": ok, "why": why,
                   "retrieval": round(len(src & retrieved) / len(src), 2) if src else 1.0,
                   "citation": round(len(src & cited) / len(src), 2) if src else (1.0 if not cited else 0.0),
                   "trap": sorted(traps & cited), "citation_ok": got.get("citation_ok")}
            if a.judge:
                history = "\n".join(f"USER: {pt['user']}\nASSISTANT: {pg['answer']}" for pt, pg in zip(s["turns"][:i - 1], r["turns"][:i - 1]))
                question = (f"(Conversation so far)\n{history}\n\n(Current message)\n{t['user']}" if history else t["user"])
                g = json.loads(chat(cfg, jt.substitute(question=question, reference=t["answer"],
                                                         rubric="; ".join(t.get("behaviour", [])) or "none", answer=got["answer"]),
                                    model=cfg["judge_model"], fmt="json"))
                row["judge"], row["judge_reason"] = g.get("score"), g.get("reason")
            trows.append(row)
        rows += trows
        scen_rows.append({"id": s["id"], "title": s["title"],
                          "pass": len(trows) == len(s["turns"]) and all(x["check"] and not x["trap"] for x in trows)})

    print(f"\n{'turn':7} {'check':6} {'retr':5} {'cite':5} {'cit_ok':6} {'judge':5}  notes")
    for x in rows:
        notes = "; ".join(x["why"][:2]) + (f"  TRAP: {', '.join(x['trap'])}" if x["trap"] else "")
        print(f"{x['id']:7} {'PASS' if x['check'] else 'fail':6} {x['retrieval']:<5} {x['citation']:<5} "
              f"{str(x['citation_ok'] if x['citation_ok'] is not None else '-'):6} {str(x.get('judge', '-')):5}  {notes}")
    print()
    for s in scen_rows:
        print(f"{s['id']} {'PASS' if s['pass'] else 'fail':5} {s['title']}")
    n = len(rows)
    reported = [x["citation_ok"] for x in rows if x["citation_ok"] is not None]
    summary = {"name": a.name, "scenarios": len(scen_rows), "scenarios_pass": sum(s["pass"] for s in scen_rows),
               "turns": n, "turn_check_pass": sum(x["check"] for x in rows),
               "retrieval_recall": round(sum(x["retrieval"] for x in rows) / n, 2),
               "citation_recall": round(sum(x["citation"] for x in rows) / n, 2),
               "trap_citations": sum(bool(x["trap"]) for x in rows),
               "citation_report_ok": f"{sum(reported)}/{len(reported)}" if reported else "not reported"}
    if a.judge:
        summary["judge_mean"] = round(sum(x["judge"] or 0 for x in rows) / n, 2)
    by_s = defaultdict(list)
    for x in rows:
        by_s[x["scenario"]].append(x["check"])
    summary["by_scenario"] = {k: f"{sum(v)}/{len(v)}" for k, v in by_s.items()}
    print("\n" + json.dumps(summary, indent=1))
    (ROOT / f"eval/results/{a.name}.chat.score.json").write_text(
        json.dumps({"summary": summary, "scenarios": scen_rows, "rows": rows}, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
