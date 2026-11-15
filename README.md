# Wartsilli synthetic corpus

Fictional OEM test data for the Sustainability Storyteller project. Every file is synthetic.
Current scale: 4 engine models, 15 suppliers, 8 vessels, 3 factories -> 50 files (27 tables, 23 documents), 12 planted defects,
13 development questions + 12 held-out questions.

## Run (Windows, from this folder)
```
pip install -r requirements.txt
python generators/run_all.py              # full pipeline (prose via Ollama, model in config/generation.yaml)
python generators/run_all.py --only P05   # regenerate selected documents (job ids: P01.., FAT-W-20, EPD-S03, ...)
python generators/run_all.py --mock       # test without an LLM
```
Steps, in order: `gen_truth.py` -> `plan_defects.py` -> `render_tables.py` -> `render_prose.py` -> `make_eval.py`.
`python generators/postprocess.py` re-cleans existing documents (duplicate headings, look-alike Unicode).

## Where to change what
| To change...                                | Edit                              |
|---------------------------------------------|-----------------------------------|
| Products, suppliers, vessels, factories, scale | `config/anchors.yaml`          |
| Which defects and how many                  | `config/defects.yaml`             |
| Model, temperature, retries, host           | `config/generation.yaml`          |
| Global writing rules / section prompt       | `prompts/system.md`, `prompts/section.md` |
| Outline, tone, length of a document type    | `prompts/doc_types/<type>.yaml`   |
| One-off documents (facts, defects)          | `jobs/prose_jobs.yaml`            |
| Per-entity documents (one per product, supplier...) | `jobs/templates.yaml`     |
| People and roles                            | `config/people.yaml`              |
| Named values `${var}` / per-item `${item_*}` | `generators/facts.py` (`python generators/facts.py` lists them) |

## Layout
- `truth/`: answer key incl. `defect_plan.json` (never give it to the system under test)
- `corpus/`: the fractured documents the system must work from
- `eval/defects.json`: all planted defects; `eval/questions.jsonl`: 13 development questions; `eval/prose_report.json`: generation log
- `eval/questions_heldout.jsonl`: 12 held-out questions. **Do not use while developing the system**; run only for final comparisons
  (`python baseline/score.py <run> --questions eval/questions_heldout.jsonl`)
- `corpus/fleet/voyage_reports/`: shipowner voyage exports (MRV scope per voyage) for FuelEU calculations

## Planted defects
Rule-based (`config/defects.yaml`): conflicting supplier questionnaires, unit mismatch, superseded EPD in archive,
test-bench export without conditions, telemetry with missing months.
Hand-placed (`jobs/prose_jobs.yaml`): tacit-only fact (P02), supplier email conflict (P04), rejected claim + outdated
assumption + incomplete LNG claim (P05), archived v2 methodology still marked approved (P10).

## Baseline: naive RAG + scoring
A deliberately simple retrieval system to measure how far plain RAG gets on the fractured corpus.
```
ollama pull nomic-embed-text                       # embedding model (set in config/baseline.yaml)
python baseline/rag_baseline.py                    # answers -> eval/results/rag_baseline.jsonl
python baseline/score.py rag_baseline              # deterministic checks, retrieval/citation recall, traps
python baseline/score.py rag_baseline --judge      # + LLM grade 0-2 per question
```
Options: `--name`, `--top-k`, `--only Q03 Q08`. Embeddings are cached per file in `baseline/.index_*.json`.
Prompts: `prompts/baseline_answer.md`, `prompts/judge.md`. Each question's `check` block in `eval/questions.jsonl`
defines what a correct answer must contain; reference answers score 13/13.
