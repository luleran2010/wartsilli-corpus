# Wartsilli synthetic corpus

Fictional OEM test data for the Sustainability Storyteller project. Every file is synthetic.

## Run (Windows, from this folder)
```
pip install -r requirements.txt
python generators/gen_truth.py        # ground truth + computed totals   -> truth/
python generators/render_tables.py    # CSV/XLSX department exports        -> corpus/
python generators/render_prose.py     # long prose via Ollama, by section  -> corpus/
python generators/make_eval.py        # questions + answers                -> eval/
```
`render_prose.py` flags: `--only P05 P07`, `--model qwen3.5:9b`, `--dry-run` (print prompts), `--mock` (no LLM).

## Where to change what
| To change...                         | Edit                              |
|--------------------------------------|-----------------------------------|
| Model, temperature, retries, host    | `config/generation.yaml`          |
| Global writing rules                 | `prompts/system.md`               |
| Per-section prompt wrapper           | `prompts/section.md`              |
| Outline, tone, length of a doc type  | `prompts/doc_types/<type>.yaml`   |
| Which documents exist, facts, defects| `jobs/prose_jobs.yaml`            |
| People and roles                     | `config/people.yaml`              |
| Named values available as `${var}`   | `generators/facts.py` (`python generators/facts.py` lists them) |
| Base numbers (product data etc.)     | `config/anchors.yaml`, `generators/gen_truth.py` |

## Layout
- `truth/`: answer key (never give it to the system under test)
- `corpus/`: the fractured documents the system must work from
- `eval/defects.json`: injected problems; `eval/questions.jsonl`: test questions; `eval/prose_report.json`: generation log

## Injected defects
tacit-only fact (P02), conflicting supplier footprint (P04 vs P03), rejected claim + outdated assumption + incomplete LNG claim (P05).
