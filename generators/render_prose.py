"""Render long prose documents section by section with a local Ollama model.

Inputs (no prompt text lives in this file):
  config/generation.yaml        model and sampling settings
  prompts/system.md             global writing rules
  prompts/section.md            per-section prompt template
  prompts/doc_types/*.yaml      outline, tone and length per document type
  jobs/prose_jobs.yaml          which documents to write and with which facts
  generators/facts.py           named values (${var}) computed from truth/

Run (where Ollama is reachable):
  python generators/render_prose.py               # all jobs
  python generators/render_prose.py --only P05    # one job
  python generators/render_prose.py --dry-run     # print prompts only
  python generators/render_prose.py --mock        # no LLM, pipeline test
"""
import argparse, json, os, re, sys, urllib.request
from pathlib import Path
from string import Template
import yaml

sys.path.insert(0, str(Path(__file__).parent))
from facts import build_context
from postprocess import clean_section
from jobs import load_jobs

ROOT = Path(__file__).resolve().parents[1]
LEAK = re.compile(r"\$\{|\{\{|\b[a-z]+_[a-z0-9]+(?:_[a-z0-9]+)*\b")
THINK = re.compile(r"<think>.*?</think>", re.S)


def load_yaml(p):
    return yaml.safe_load((ROOT / p).read_text(encoding="utf-8"))


def fill(obj, ctx):
    """Recursively substitute ${var} in strings; fails loudly on unknown variables."""
    if isinstance(obj, str):
        return Template(obj).substitute(ctx)
    if isinstance(obj, list):
        return [fill(x, ctx) for x in obj]
    if isinstance(obj, dict):
        return {fill(k, ctx): fill(v, ctx) for k, v in obj.items()}
    return obj


def who(role, ctx):
    return ctx.get(role, role)


def call_ollama(cfg, system, user, seed):
    body = {"model": cfg["model"], "stream": False,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "options": {"temperature": cfg["temperature"], "seed": seed,
                        "num_ctx": cfg["num_ctx"], "num_predict": cfg["num_predict"]}}
    if cfg.get("think") is not None:
        body["think"] = cfg["think"]
    req = urllib.request.Request(f"{cfg['ollama_host'].rstrip('/')}/api/chat", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        text = json.loads(r.read())["message"]["content"]
    return THINK.sub("", text).strip()


def assemble(job, dtype, parts, ctx, model):
    footer = f"SYNTHETIC - Wartsilli test corpus | job {job['id']} | model {model}"
    if dtype["format"] == "eml":
        msgs = []
        for i, (sec, text) in enumerate(parts):
            subj = ("Re: " if i else "") + job["title"]
            msgs.append(f"From: {who(sec['author'], ctx)}\nTo: {who(sec['to'], ctx)}\n"
                        f"Date: {sec['date']}\nSubject: {subj}\n\n{text}\n")
        return f"X-Synthetic: {footer}\n\n" + "\n-----Original message-----\n".join(reversed(msgs))
    head = f"Author: {who(job['author'], ctx)}\nDate: {job['date']}\n"
    if dtype["format"] == "txt":
        body = "\n\n".join(f"{sec['heading'].upper()}\n{text}" for sec, text in parts)
        return f"{job['title'].upper()}\n{head}\n{body}\n\n[{footer}]\n"
    body = "\n\n".join(f"## {sec['heading']}\n\n{text}" for sec, text in parts)
    return f"# {job['title']}\n\n{head.replace(chr(10), '  ' + chr(10))}\n{body}\n\n---\n{footer}\n"


def render_job(job, dtype, cfg, prompts, ctx, mode):
    sections = [s for s in (job.get("sections") or dtype["sections"]) if s["heading"] not in job.get("skip_sections", [])]
    outline = "\n".join(f"- {s['heading']}" for s in sections)
    facts = "\n".join(f"- {f}" for f in job["facts"])
    must = job.get("must_include", {})
    parts, problems = [], []
    for sec in sections:
        author = who(sec.get("author", job["author"]), ctx)
        previous = ("\n".join(f"[{s['heading']}] {t[:500]}..." for s, t in parts[-2:]) or "(nothing yet - this is the first section)")
        user = Template(prompts["section"]).substitute(
            title=job["title"], doc_label=dtype["label"], tone=dtype["tone"], task=job["task"],
            outline=outline, previous=previous, heading=sec["heading"], author=author,
            date_line=f"Date: {sec.get('date') or job['date']} (use this date wherever the text needs one)\n",
            instruction=sec["instruction"], words=sec["words"],
            format_note="Markdown tables are allowed." if dtype["format"] != "eml" else
                        "Write the complete email body including greeting and signature.",
            facts=facts)
        if mode == "dry":
            print(f"----- {job['id']} / {sec['heading']}\n{user}\n")
            continue
        required = must.get(sec["heading"], [])
        for attempt in range(cfg["retries"]):
            if mode == "mock":
                text = f"(mock text for {sec['heading']}) " + " ".join(required)
            else:
                text = call_ollama(cfg, prompts["system"], user, cfg["seed"] + attempt)
            text = clean_section(text, sec["heading"], job["title"], dtype["format"])
            missing = [s for s in required if s not in text]
            leaks = sorted(set(LEAK.findall(text)))
            if not missing and not leaks:
                break
            print(f"   {sec['heading']}: retry {attempt + 1} (missing={missing}, leaks={leaks[:5]})")
        if missing or leaks:
            problems.append({"section": sec["heading"], "missing": missing, "leaks": leaks})
        parts.append((sec, text))
        print(f"   {sec['heading']}: {len(text.split())} words")
    if mode == "dry":
        return None
    doc = assemble(job, dtype, parts, ctx, "mock" if mode == "mock" else cfg["model"])
    for s in must.get("*", []):
        if s not in doc:
            problems.append({"section": "*", "missing": [s]})
    out = ROOT / "corpus" / job["path"]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    return {"job": job["id"], "path": job["path"], "words": len(doc.split()), "problems": problems}


def job_hash(job, dtype, cfg, prompts, mode):
    """Fingerprint of everything that determines a document; unchanged hash -> the document can be reused."""
    import hashlib
    key = {"job": job, "dtype": dtype, "prompts": prompts, "mode": mode,
           "model": None if mode == "mock" else [cfg["model"], cfg["temperature"], cfg["seed"], cfg["num_predict"]]}
    return hashlib.sha1(json.dumps(key, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model"); ap.add_argument("--only", nargs="*")
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--mock", action="store_true")
    ap.add_argument("--force", action="store_true", help="regenerate even if inputs are unchanged")
    a = ap.parse_args()
    cfg = load_yaml("config/generation.yaml")
    if a.model:
        cfg["model"] = a.model
    if os.environ.get("OLLAMA_HOST"):
        h = os.environ["OLLAMA_HOST"]
        cfg["ollama_host"] = h if h.startswith("http") else f"http://{h}"
    prompts = {k: (ROOT / f"prompts/{k}.md").read_text(encoding="utf-8") for k in ("system", "section")}
    ctx = build_context()
    jobs = load_jobs(ctx)

    (ROOT / "eval").mkdir(exist_ok=True)
    defects = [{"job": j["id"], "path": j["path"], **d} for j in jobs for d in j.get("defects", [])]
    (ROOT / "eval/defects_prose.json").write_text(json.dumps(defects, indent=2, ensure_ascii=False), encoding="utf-8")
    (ROOT / "eval/manifest_prose.json").write_text(json.dumps(sorted(j["path"] for j in jobs), indent=1), encoding="utf-8")

    mode = "dry" if a.dry_run else "mock" if a.mock else "llm"
    cache_path, report_path = ROOT / "eval/.prose_cache.json", ROOT / "eval/prose_report.json"
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    report = {r["job"]: r for r in json.loads(report_path.read_text(encoding="utf-8"))} if report_path.exists() else {}
    todo = [j for j in jobs if not a.only or j["id"] in a.only]
    done = reused = 0
    for i, job in enumerate(todo, 1):
        dtype = load_yaml(f"prompts/doc_types/{job['doc_type']}.yaml")
        h = job_hash(job, dtype, cfg, prompts, mode)
        if mode != "dry" and not a.force and cache.get(job["path"]) == h and (ROOT / "corpus" / job["path"]).exists():
            reused += 1
            continue
        print(f"== [{i}/{len(todo)}] {job['id']} {job['path']}", flush=True)
        r = render_job(job, dtype, cfg, prompts, ctx, mode)
        if r:
            done += 1
            report[job["id"]] = r
            cache[job["path"]] = h
            # save after every document, so an interrupted run resumes where it stopped
            report_path.write_text(json.dumps(list(report.values()), indent=2, ensure_ascii=False), encoding="utf-8")
            cache_path.write_text(json.dumps(cache, indent=1), encoding="utf-8")
            print(f"   -> {r['words']} words, {'OK' if not r['problems'] else 'WARN ' + json.dumps(r['problems'])}", flush=True)
    if mode != "dry":
        current = {j["id"] for j in jobs}
        report = {k: v for k, v in report.items() if k in current}          # forget removed jobs
        report_path.write_text(json.dumps(list(report.values()), indent=2, ensure_ascii=False), encoding="utf-8")
        warns = [k for k, v in report.items() if v["problems"]]
        print(f"\n{done} generated, {reused} unchanged and reused, {len(warns)} with warnings {warns if warns else ''}")


if __name__ == "__main__":
    main()
