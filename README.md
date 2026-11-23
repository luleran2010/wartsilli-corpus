# Wartsilli synthetic corpus

Fictional OEM test data for the Sustainability Storyteller project. Every file is synthetic.
Current scale: 10 engine models, 40 suppliers, 25 vessels (20 with telemetry), 6 customers, 6 sites, 3 tenders
-> 137 files (69 tables, 68 documents), 24 planted defects, 13 development questions + 12 held-out questions.
The previous 50-file corpus is tagged `stage-50` in git.

## Run (Windows, from this folder)
```
pip install -r requirements.txt
python generators/run_all.py              # full pipeline (prose via Ollama, model in config/generation.yaml);
                                          # unchanged documents are reused, an interrupted run resumes where it stopped
python generators/run_all.py --only P05   # regenerate selected documents (job ids: P01.., FAT-W-20, EPD-S03, ...)
python generators/run_all.py --force      # regenerate every document
python generators/run_all.py --mock       # test without an LLM
python generators/run_all.py --no-clean   # keep corpus files the current plan no longer produces (default: removed)
```
Steps, in order: `gen_truth.py` -> `plan_defects.py` -> `render_tables.py` -> `render_prose.py` -> `make_eval.py`.
`python generators/postprocess.py` re-cleans existing documents (duplicate headings, look-alike Unicode).
`python generators/make_demo_corpus.py` copies a 55-file demonstration subset into `corpus_demo/` (the Storyteller demo workspace reads it); two extra planted defects there are listed in the script and are not in `eval/`.

## Where to change what
| To change...                                | Edit                              |
|---------------------------------------------|-----------------------------------|
| Products, suppliers, vessels, factories, scale | `config/anchors.yaml`          |
| Which defects and how many                  | `config/defects.yaml`             |
| Model, temperature, retries, host           | `config/generation.yaml`          |
| Global writing rules / section prompt       | `prompts/system.md`, `prompts/section.md` |
| Outline, tone, length of a document type    | `prompts/doc_types/<type>.yaml`   |
| One-off documents (facts, defects)          | `jobs/prose_jobs.yaml`            |
| Per-entity documents (one per product, supplier, customer, tender, vessel...) | `jobs/templates.yaml` |
| Which entities get planted variants         | `config/defects.yaml` + `generators/plan_defects.py` |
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
Rule-based (`config/defects.yaml`): conflicting supplier questionnaires and emails, unit mismatch, superseded EPDs in archive,
test-bench exports without conditions, telemetry with missing months, customer emails with v2 assumptions or the rejected
claim, a service report whose load contradicts telemetry.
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
