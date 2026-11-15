"""Naive RAG baseline: chunk every corpus file, embed, retrieve top-k, answer with a local model.

It is deliberately simple (no metadata, no versioning, no conflict handling), so it shows
how far plain retrieval gets on the fractured corpus.

    python baseline/rag_baseline.py                 # answers -> eval/results/<name>.jsonl
    python baseline/rag_baseline.py --name rag_k4 --top-k 4
    python baseline/rag_baseline.py --mock          # no Ollama: fake embeddings, answer = retrieved text
Settings: config/baseline.yaml   Prompt: prompts/baseline_answer.md
"""
import argparse, hashlib, json, sys, time
from pathlib import Path
from string import Template
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from common import ROOT, load_cfg, embed, chat

CORPUS = ROOT / "corpus"
TEXT = {".md", ".txt", ".eml", ".csv"}


def file_text(p):
    if p.suffix in TEXT:
        return p.read_text(encoding="utf-8", errors="replace")
    if p.suffix == ".xlsx":
        return "\n\n".join(f"Sheet: {name}\n{df.to_csv(index=False)}"
                           for name, df in pd.read_excel(p, sheet_name=None).items())
    return None


def chunks(text, size, overlap):
    """Paragraph-aware chunks of ~size characters with overlap."""
    paras, out, cur = [x for x in text.split("\n\n") if x.strip()], [], ""
    for para in paras:
        if cur and len(cur) + len(para) > size:
            out.append(cur)
            cur = cur[-overlap:]
        cur = (cur + "\n\n" + para).strip()
        while len(cur) > size * 1.5:            # very long paragraph / table
            out.append(cur[:size]); cur = cur[size - overlap:]
    if cur:
        out.append(cur)
    return out


def fake_embed(texts, dim=256):
    """Mock mode: bag-of-words hashing so retrieval still roughly works without Ollama."""
    out = []
    for t in texts:
        v = np.zeros(dim)
        for w in t.lower().split():
            v[int(hashlib.md5(w.encode()).hexdigest(), 16) % dim] += 1
        out.append(v.tolist())
    return out


def build_index(cfg, mock):
    """Chunk + embed the corpus; cache by file content hash in baseline/.index_<model>.json."""
    cache_path = ROOT / f"baseline/.index_{'mock' if mock else cfg['embed_model'].replace(':', '_')}.json"
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    index, new = [], 0
    for p in sorted(CORPUS.rglob("*")):
        text = file_text(p) if p.is_file() else None
        if not text:
            continue
        rel = str(p.relative_to(CORPUS)).replace("\\", "/")
        h = hashlib.sha1((text + str(cfg["chunk_chars"]) + str(cfg["chunk_overlap"])).encode()).hexdigest()
        if cache.get(rel, {}).get("hash") != h:
            cs = [f"[{rel}]\n{c}" for c in chunks(text, cfg["chunk_chars"], cfg["chunk_overlap"])]
            vecs = fake_embed(cs) if mock else [v for i in range(0, len(cs), 16) for v in embed(cfg, cs[i:i + 16])]
            cache[rel] = {"hash": h, "chunks": cs, "vectors": vecs}
            new += 1
        index += [(rel, c, v) for c, v in zip(cache[rel]["chunks"], cache[rel]["vectors"])]
    cache_path.write_text(json.dumps(cache), encoding="utf-8")
    print(f"index: {len(index)} chunks from {len(cache)} files ({new} newly embedded)")
    return index


def retrieve(cfg, index, question, k, mock):
    q = np.array(fake_embed([question])[0] if mock else embed(cfg, [question])[0])
    M = np.array([v for _, _, v in index])
    sims = M @ q / (np.linalg.norm(M, axis=1) * np.linalg.norm(q) + 1e-9)
    top = np.argsort(-sims)[:k]
    return [(index[i][0], index[i][1], float(sims[i])) for i in top]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="rag_baseline"); ap.add_argument("--top-k", type=int)
    ap.add_argument("--only", nargs="*"); ap.add_argument("--questions", default="eval/questions.jsonl"); ap.add_argument("--mock", action="store_true")
    a = ap.parse_args()
    cfg = load_cfg()
    k = a.top_k or cfg["top_k"]
    tmpl = Template((ROOT / "prompts/baseline_answer.md").read_text(encoding="utf-8"))
    index = build_index(cfg, a.mock)
    qs = [json.loads(l) for l in (ROOT / a.questions).read_text(encoding="utf-8").splitlines() if l.strip()]
    out_dir = ROOT / "eval/results"; out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for q in qs:
        if a.only and q["id"] not in a.only:
            continue
        t0 = time.time()
        hits = retrieve(cfg, index, q["question"], k, a.mock)
        context = "\n\n---\n\n".join(c for _, c, _ in hits)
        answer = hits[0][1] if a.mock else chat(cfg, tmpl.substitute(context=context, question=q["question"]))
        results.append({"id": q["id"], "question": q["question"], "answer": answer,
                        "retrieved": [{"file": f, "score": round(s, 3)} for f, _, s in hits],
                        "seconds": round(time.time() - t0, 1)})
        print(f"{q['id']}: {results[-1]['seconds']}s, top file {hits[0][0]}")
    out = out_dir / f"{a.name}{'_mock' if a.mock else ''}.jsonl"
    if a.only and out.exists():                 # --only: replace those questions, keep the rest
        keep = [json.loads(l) for l in out.read_text(encoding="utf-8").splitlines() if l.strip()]
        done = {r["id"] for r in results}
        results = sorted([r for r in keep if r["id"] not in done] + results, key=lambda r: r["id"])
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in results), encoding="utf-8")
    print(f"answers -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
