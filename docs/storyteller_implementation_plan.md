# Sustainability Storyteller: implementation plan

Version 1, 2026-11-15. Written for the session that implements the system. This document is self-contained:
everything needed to start is described here or in the referenced folders.

---

## 0. How to use this document

**Scope of the implementing session:** build the Storyteller system (knowledge layer, calculation modules,
answering and narrative generation, and the calculation-module generator). Do **not** change the synthetic
data generator; it lives in its own repository and session. If more or different test data is needed,
write the request down (section 9.3) and it will be produced there.

**Existing assets**

| Asset | Location | What it is |
|---|---|---|
| Synthetic corpus repo | `C:\Users\luler\Development\wartsilli-corpus` | Fictional OEM "Wartsilli Oyj": `corpus/` (137 files, git tag `stage-137`), `truth/` (answer key), `eval/` (13 dev questions, 12 held-out questions, defects, baseline results), `baseline/` (naive RAG + scorer) |
| FuelEU library | `C:\Users\luler\Development\nordwerk\backend\src\fueleu` | Traceable pydantic calculation graph for FuelEU Maritime (Regulation (EU) 2023/1805), generated with Claude: `trace.py`, `graph.py`, `calc/`, `factors/`, `models.py`, `assess.py`, `flexibility.py`, `pooling.py` |
| Kompass chat agent | `C:\Users\luler\Development\nordwerk\backend\src\kompass` | Chat agent over FuelEU traces, generated with Claude: agent loop with tools, `{{F3}}` fact references, citation checker with one repair round, FastAPI + SSE server, single-page UI. Basis for the consulting chat (5.8); may be copied and modified |
| Frontend plan | `docs/storyteller_frontend_plan.md` (this repo) | Web application and HTTP API for companies; built on this plan |
| Local models | Ollama on the developer laptop | `gemma4:12b` (chat), `nomic-embed-text` (embeddings) |

**Hard rules**

1. The system under test reads **only** `corpus/` and its own `config/`/`profiles/`. It must never read
   `truth/`, `eval/defects.json`, `eval/questions.jsonl`, `eval/questions_heldout.jsonl` or
   `eval/chat_scenarios.jsonl`. Violating this makes
   every score meaningless.
   Add a test that fails if any runtime module opens a path under `truth/` or `eval/`.
2. **The language model never does arithmetic.** Every number in an answer or narrative is a `CalcStep`
   produced by code, or a value quoted from a document with its source.
3. Runtime is local (Ollama). Development-time tools (the code generator, section 6) use Claude.
4. Nothing company-specific in the core packages. Wartsilli lives in `profiles/wartsilli/`.
5. The FuelEU library and the Kompass chat agent may be **copied and modified** into the new codebase (permission
   given by their owner). Keep the FuelEU tests passing after the move.

---

## 1. Goal and success criteria

The system turns fractured engineering and sustainability information into **correct, traceable answers and
narratives**: it knows which source is current and authoritative, notices conflicts and gaps, computes figures
with code, and cites every number.

**Measured on** `eval/questions.jsonl` (13 questions) with `baseline/score.py` (deterministic checks,
retrieval recall, citation recall, trap citations, optional LLM judge).

| Run | Checks passed | Judge mean | Trap citations | Notes |
|---|---|---|---|---|
| Naive RAG baseline (`rag_baseline`, stage-137 corpus) | 7/13 | 1.38 | 0 | retrieval recall 0.60, citation recall 0.53 |
| Target after phase 2 | >= 10/13 | >= 1.6 | 0 | Q08, Q10 fixed |
| Target after phase 3 | >= 12/13 | >= 1.7 | 0 | Q06, Q12, Q13 fixed |
| Target after phase 4 | 13/13 | >= 1.8 | 0 | Q09 fixed, Q03/Q08 explain conflicts |

Baseline failures and their cause (observed on the earlier 50-file corpus; re-check against `eval/results/rag_baseline.jsonl` for stage-137):

| Q | Type | Baseline behaviour | Fixed by |
|---|---|---|---|
| Q06 | calculation | needs rated power + SFOC interpolated at 65% load + v3 assumptions + emission factor (W-38, container; not stated anywhere) | Calculation modules (5.5) |
| Q08 | reconciliation | Retrieved EPD and questionnaire, chose questionnaire value | Source rules (5.4) |
| Q09 | normalisation | Noticed implausibility, no reason, no EPD value | Plausibility checks (5.4) |
| Q10 | version awareness | Used expired 2021 EPD; current EPD not retrieved | Catalog (5.2) + entity index (5.3) |
| Q12 | coverage | Claimed telemetry complete (9 of 12 months present) | Structured store + completeness checks (5.5) |
| Q13 | aggregation | Said information missing (it is in the Q3 update and the facility files) | Entity/topic routing (5.3) + structured store (5.5) |

---

## 2. The corpus in brief (what the system must handle)

Stage-137 (git tag `stage-137`): 137 files = 68 documents (~72k words, generated with gemma4:12b) + 69 tables.

- **Documents** (68, Markdown/TXT/EML): methodology notes (Category 11 v3 and archived v2, Scope 1/2 operations),
  FAT reports for 10 engines, 14 supplier EPD summaries (+ 2 archived, expired EPDs), 9 supplier email threads,
  6 customer email threads, 3 tender requests + 3 draft answers, 7 meeting notes (assumptions workshop, supplier
  data review, claims review board, fleet data review, 3 tender kickoffs), 6 service reports, quarterly updates
  Q1-Q3 and a full-year summary.
- **Tables** (69, CSV/XLSX): test-bench curves (10), vendor spend, 24 supplier carbon questionnaires, vessel
  telemetry (20), shipowner voyage reports with MRV scope per voyage (6), deliveries (full year + by quarter),
  facility energy (6), claim register.
- **Entities:** 10 engine models (W-14 ... W-50DF, incl. dual-fuel W-32DF/W-34DF/W-50DF and gas engine W-25SG),
  40 suppliers (S01-S40, "Supplier A Oy" ... "Supplier AN Oy"), 25 vessels (V01-V25, named), 6 customers (K1-K6),
  6 sites, 3 tenders (T1-T3), 11 people, 4 sustainability claims (C01-C04).
- **Planted defects** (24): conflicting values (supplier emails, questionnaires, a service report vs telemetry),
  unit mismatches, superseded EPDs, archived methodology still marked approved, test exports without conditions,
  telemetry gaps, a tacit fact in meeting notes, rejected claim used by sales (two threads), outdated v2
  assumptions in a customer email, an incomplete LNG claim. **Version trap:** Q1 and Q2 updates use methodology v2,
  Q3 and the full-year summary use v3.
- Sales and sustainability use **different segment names** ("Merchant - Container" vs "container vessels").

The defect list is the specification of what the knowledge layer must detect. Do not read `eval/defects.json`
at runtime; it may be used in tests that measure detection recall.

---

## 3. Architecture

```mermaid
flowchart TB
    corpus[("corpus/<br/>documents + tables")]
    profile[["Company profile: config/ + profiles/company/<br/>document types, entities, source rules,<br/>plausibility ranges, calc modules"]]

    subgraph knowledge ["Knowledge layer - text documents"]
        direction LR
        I["1 Ingest + catalog<br/>type, date, version, status"] --> E["2 Entity index<br/>aliases to canonical ids"] --> F["3 Fact table<br/>rules, conflicts, plausibility"]
    end

    subgraph numbers ["Numbers layer - tables"]
        direction LR
        S["4a Structured store<br/>SQLite + completeness checks"] --> M["4b Calculation modules<br/>every result is a Trace"]
    end

    corpus --> I
    corpus --> S
    F -- "resolved facts as inputs" --> M
    profile -.-> knowledge
    profile -.-> M

    F --> O["5 Orchestrator<br/>route question, gather evidence, call tools"]
    M --> O
    O --> W["6 Answer / narrative writer (LLM)<br/>claim guard, number checks"]
    W --> OUT[/"Answer + citations + Trace graph"/]
    F --> CH["7 Consulting chat (from Kompass)<br/>tools over facts, traces, documents;<br/>fact references + citation check"]
    M --> CH
    CH --> OUT

    subgraph dev ["Development time"]
        direction LR
        D["Regulation or<br/>methodology document"] --> G["Calc-module<br/>generator agent"] --> MOD["Calc module<br/>code + tests"]
    end
    MOD -. "registered" .-> M
```

How to read it: text documents flow through the knowledge layer (steps 1-3) and tables through the numbers layer
(4a-4b); resolved facts become the inputs of the calculation modules; the orchestrator (5) combines both, and the
writer (6) produces the answer with citations and the calculation trace. Dashed lines are configuration and
development-time inputs, not runtime data flow.

**Design principles**

- **Everything is evidence with provenance.** A document chunk, a table cell, an extracted fact and a computed
  value all carry `source`, `status` and (for computed values) a dependency trace.
- **Deterministic first, LLM second.** Rules, parsers and SQL do what they can; the LLM is used for extraction
  of unstructured text, routing, and writing. LLM outputs are always validated against a pydantic schema.
- **Config over code.** Document types, entity aliases, source priority, plausibility ranges and the list of
  calculation modules are YAML in a company profile.

---

## 4. Repository layout

New repository, e.g. `C:\Users\luler\Development\storyteller` (sibling of `wartsilli-corpus`).

```
storyteller/
  pyproject.toml
  config/
    settings.yaml                 # corpus_path, models, top_k, paths; no company data
  profiles/
    wartsilli/
      profile.yaml                # reporting date, company name, language
      document_types.yaml         # how to recognise each document type + which fields to extract
      entities.yaml               # entity types and seed aliases (optional; most are discovered)
      source_rules.yaml           # precedence per attribute
      plausibility.yaml           # value ranges per attribute and unit
      calc_modules.yaml           # which calculation modules are active, and their input bindings
  src/storyteller/
    tracecalc/                    # generalised from fueleu.trace + fueleu.graph (5.1)
    ingest/                       # loaders, chunking, catalog (5.2)
    entities/                     # entity index (5.3)
    facts/                        # extraction, rules, conflicts, plausibility (5.4)
    store/                        # SQLite structured store, completeness checks, trace index (5.5)
    calc/                         # calculation module API + registry (5.5)
      modules/
        fueleu/                   # ported FuelEU library
        cat11_use_phase/          # Scope 3 Category 11 per methodology note
    orchestrator/                 # routing, evidence assembly, tool calling (5.6)
    writer/                       # answers and narratives, claim guard (5.6, 5.7)
    chat/                         # consulting chat ported from Kompass (5.8)
    api/                          # FastAPI layer for the web app (frontend plan, section 5)
    codegen/                      # calculation-module generator agent (section 6)
    llm.py                        # Ollama client (chat, embed, JSON-schema output)
  prompts/                        # every prompt as a separate file
  web/                            # Vue frontend (frontend plan)
  tests/
  runs/                           # run outputs (answers + traces/), scored with wartsilli-corpus/baseline/score.py
```

Answers for scoring are written in the same JSONL format as `wartsilli-corpus/baseline/rag_baseline.py`
(`id`, `question`, `answer`, `retrieved: [{file, score}]`), into `wartsilli-corpus/eval/results/<run>.jsonl`,
then scored with `python baseline/score.py <run> --judge` in the corpus repo.

---

## 5. Component specifications

### 5.1 `tracecalc`: traceable calculation core (from the FuelEU library)

Copy `fueleu/trace.py` and `fueleu/graph.py` (+ `graph_template.html`) into `storyteller/tracecalc/` and
generalise:

- Keep `CalcStep` (frozen, `Decimal` value, `unit`, `kind`, `formula`, `legal_ref`, `source`, `inputs`,
  `depends_on`, `notes`) and `Trace` (`record`, `lineage`, `explain`, `link_upstream`).
- **Add `evidence`** to `CalcStep`:

  ```python
  class Evidence(BaseModel):
      source: str                    # corpus-relative path
      locator: str | None = None     # section heading, sheet/cell, line range
      status: Literal["current", "superseded", "expired", "unknown"] = "unknown"
      doc_date: date | None = None
      quote: str | None = None       # short verbatim snippet the value was read from

  class Alternative(BaseModel):     # a rejected competing value
      value: Decimal; unit: str
      evidence: Evidence
      reason: str                    # "questionnaire overruled by valid EPD (rule supplier_pcf)"

  # CalcStep gains:
  evidence: tuple[Evidence, ...] = ()
  alternatives: tuple[Alternative, ...] = ()
  ```

  Keep `source` for backward compatibility (= `evidence[0].source`).
- Rename `legal_ref` semantics to "reference" in docs (keeps the field name): regulation article **or**
  methodology section ("Methodology note v3, section Reporting boundary and calculation method").
- Add `Trace.to_json()` / `Trace.from_json()` (pydantic dump/validate) and `Trace.citations(id)` returning the
  distinct evidence sources in a step's lineage (used by the writer for citations).
- `graph.py`: keep `to_html`, `to_mermaid`, `to_dot`; show `evidence.status` (e.g. strike-through for
  superseded alternatives) and alternatives in the node details.
- Port the FuelEU tests and add tests for `evidence`, `alternatives`, `citations`.

### 5.2 Ingest and document catalog (step 1)

**Input:** every file under `corpus_path`. **Output:** `catalog.sqlite` table `documents` and chunk index.

| Field | How it is obtained |
|---|---|
| `path`, `format` | file system |
| `doc_type` | rules in `document_types.yaml` (folder, filename pattern, header keywords); LLM classification fallback with enum output |
| `title`, `author`, `doc_date` | header parsing (`Author:`, `Date:`, email `Date:`), LLM fallback |
| `version` | regex (`v2`, `v3`, `(v3)`, "2021 edition"), LLM fallback |
| `valid_until` | regex on "valid until", LLM fallback |
| `entities` | from step 2 (back-filled) |
| `status` | **derived**, never read from a single field: `expired` if `valid_until < reporting_date`; `superseded` if a document of the same `doc_type` and same main entity has a higher version or later date; `archived_location` flag if the path contains an archive folder (a hint, not proof); else `current` |
| `status_reason` | human-readable explanation, used in citations |

Chunking: paragraph-aware (~1,200 characters, 200 overlap) for text; tables are **not** chunked as text in the
main path; they go to the structured store (5.5). Keep a text rendering of small tables for retrieval only.

Embeddings: Ollama `nomic-embed-text`, cached by content hash (same approach as `baseline/rag_baseline.py`).

**Acceptance:** the catalog marks both archived EPDs (`procurement/archive/EPD_summary_*_2021.md`) as expired and
`sustainability/archive/methodology_note_cat11_v2.md` as superseded by the v3 note, without access to `truth/`.

### 5.3 Entity index (step 2)

**Goal:** a question or document mentioning an entity in any form resolves to one canonical id.

- Entity types from `profiles/wartsilli/entities.yaml`: `product`, `supplier`, `vessel`, `facility`, `person`,
  `claim`, `segment`, `customer`.
- **Discovery from structured sources first:** vendor spend (supplier id, name, commodity), questionnaires,
  telemetry headers (vessel name, engine type), deliveries (product, segment label), claim register.
- **Aliases:** canonical id plus all observed names (`S05` = "Supplier E Oy" = "Supplier E"; `V05` = "Hanse
  Feeder"; segment `container` = "Merchant - Container" = "container vessels").
- **Mention detection:** dictionary match (aliases, case-insensitive), then LLM for ambiguous mentions.
- **Retrieval use:** if a question mentions entity X, the candidate set = all chunks and table rows linked to X,
  ranked by similarity, plus the normal top-k. Current-status documents rank above superseded/expired ones;
  superseded/expired are kept but labelled.

**Acceptance:** for Q10 ("Which EPD value is valid for <supplier>?") both the current and the archived EPD of that
supplier are retrieved and labelled with their status.

### 5.4 Fact table, source rules, conflicts and plausibility (step 3)

**Fact extraction** into table `facts`:
`(entity_id, attribute, value, unit, evidence, extracted_by, confidence)`.

- Structured sources: direct mapping (questionnaire "Carbon footprint, cradle-to-gate" -> `supplier.pcf`).
- Text sources: LLM extraction per document type with a JSON schema listing the attributes that document
  type can contain (`document_types.yaml`, e.g. EPD -> `pcf`, `pcf_a1`, `valid_until`; methodology note ->
  `assumption.<segment>.{hours,load,lifetime}`, `emission_factor.<fuel>`, `gwp_ch4`). Every extracted value must
  appear verbatim in the source text; reject otherwise.

**Source rules** (`profiles/wartsilli/source_rules.yaml`), example:

```yaml
supplier.pcf:
  precedence: [epd, questionnaire, email]      # by doc_type
  require_status: current                      # expired/superseded sources lose regardless of type
  note: "Agreed in supplier data review 2025-10-15: EPD preferred, questionnaire only where no EPD exists"
assumption.*:
  precedence: [methodology_note]
  prefer: highest_version
claim.*:
  authority: claim_register                    # only claims with status approved may be used in output
default:
  precedence: [methodology_note, epd, test_report, management_update, meeting_notes, questionnaire, email]
```

**Resolution:** group facts by `(entity_id, attribute)`; if values differ beyond a tolerance -> `conflict`.
Pick the winner by rules; record losers as `Alternative`s with the reason. Output table `resolved_facts`.

**Plausibility** (`plausibility.yaml`): range and unit per attribute, e.g. `supplier.pcf` in tCO2e/t: 0.1-20.
Out-of-range values get a diagnosis attempt: if value/1000 is in range -> "probable kg/t labelled as t/t".

**Acceptance:**
- All conflicting questionnaires and supplier emails: EPD value wins, conflict recorded (Q03, Q08, H04).
- Both unit-mismatch questionnaires flagged as probable kg/t errors; EPD value used (Q09).
- The service report load that contradicts telemetry is flagged; telemetry wins.
(Targets are listed in `truth/defect_plan.json`; use it only in offline tests.)

### 5.5 Structured store and calculation modules (step 4)

**4a. Structured store.** Load every CSV/XLSX into SQLite with normalised column names and a `source_file`
column. Keep a table registry: name, source file, columns, units (parsed from headers like `SFOC_g/kWh`), entity
links. **Completeness checks** run at load time and are stored as facts, e.g. time series per vessel:
months present vs expected (e.g. V20 Riga Courier: 9 of 12, missing 2025-05..07).

Tools exposed to the orchestrator (pydantic input/output models, auto-converted to JSON schema):

| Tool | Purpose |
|---|---|
| `sql_query(query)` | read-only SELECT on the store (whitelisted tables, row limit) |
| `table_info(entity or topic)` | which tables exist and what they contain |
| `completeness(entity, series)` | coverage report for a time series |
| `get_fact(entity, attribute)` | resolved fact with evidence and alternatives |
| `run_calc(module, inputs)` | run a calculation module, returns a `Trace` |

**4b. Calculation module API** (company-agnostic; the generator in section 6 produces modules of this shape):

```python
class CalcModuleSpec(BaseModel):
    id: str                       # "cat11_use_phase"
    name: str
    reference_document: str       # document the formulas come from
    reference_version: str
    outputs: list[str]            # headline step ids

class CalcModule(Protocol):
    spec: CalcModuleSpec
    Inputs: type[BaseModel]       # every field: description, unit; values are Sourced[Decimal]
    def factors(self) -> FactorTable: ...                 # versioned data, like fueleu/factors/*.json
    def compute(self, inputs: BaseModel, factors: FactorTable) -> ModuleResult: ...

class ModuleResult(BaseModel):
    headline: dict[str, CalcStep]
    trace: Trace

Sourced = Annotated[...]          # a value plus Evidence (+ Alternatives); recorded as kind="input"
```

- **Input binding** (`calc_modules.yaml`): maps module inputs to fact-table attributes, so a module never
  searches documents itself:

  ```yaml
  cat11_use_phase:
    inputs:
      rated_power_mw: "product.{product}.rated_mw"
      sfoc_curve: "product.{product}.sfoc_curve"
      avg_load_pct: "assumption.{segment}.load"
      hours_per_year: "assumption.{segment}.hours"
      lifetime_years: "assumption.{segment}.lifetime"
      ef_mgo: "emission_factor.mgo"
  ```

- **Modules for Wartsilli:**
  - `cat11_use_phase`: one engine and fleet totals per Scope 3 Category 11 as described in
    `corpus/sustainability/methodology_note_cat11_v3.md` (fuel = power x load x hours x lifetime x SFOC at load;
    CO2 = fuel x emission factor by fuel share; plus methane slip x GWP100 for gas operation). SFOC at load is
    linear interpolation between test points; record the two bracketing points as dependencies.
  - `fueleu`: the ported library. Adapter from telemetry (monthly MGO/LNG tonnes per vessel) to
    `ReportingInput`. Record assumptions explicitly in the trace: EU-scope share of energy (telemetry does not
    split voyages), consumer type, methane slip source (test report vs Annex II default).
  - `scope12_operations`: Scope 1 (natural gas, test-bed fuel) and Scope 2 location-based (electricity x
    (1 - renewable share) x grid factor) per facility.
- **Linking:** use `Trace.link_upstream` to join an engine-level trace (SFOC from the FAT report) into the FuelEU
  trace of a customer vessel, so one fact feeds both the OEM's Category 11 and the customer's FuelEU balance.

**4c. Trace storage.** Every calculation result is persisted, so any number in any answer or narrative can be
audited later and recalculated when an input changes.

- **Trace files:** one JSON file per calculation, written with `Trace.to_json()`:
  `runs/<run>/traces/<trace_id>.json`. `trace_id` = `<module>:<hash(module_version + inputs_hash)[:12]>` (e.g.
  `cat11_use_phase:3f9a1c0b7d2e`), so the same module version with the same inputs always maps to the same file,
  and a new module version or a changed input always gets a new one.
- **Index table** in the structured store (SQLite):

  ```sql
  CREATE TABLE calc_results (
    trace_id        TEXT PRIMARY KEY,
    module          TEXT NOT NULL,      -- cat11_use_phase, scope12_operations, fueleu, ...
    module_version  TEXT NOT NULL,      -- code version + reference document version (e.g. "1.0/methodology v3")
    inputs_hash     TEXT NOT NULL,      -- hash of all input values, units and their evidence sources
    headline_id     TEXT NOT NULL,      -- CalcStep id of the main result
    headline_value  TEXT NOT NULL,      -- Decimal as text, never float
    unit            TEXT NOT NULL,
    run             TEXT NOT NULL,
    created_at      TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'current'   -- current | stale
  );
  CREATE TABLE calc_inputs (            -- which facts each result used (for change tracking)
    trace_id TEXT, fact_key TEXT, evidence_source TEXT,
    PRIMARY KEY (trace_id, fact_key)
  );
  ```

- **Reuse:** before running a module, look up `(module, module_version, inputs_hash)`; if a current result exists,
  return the stored trace instead of recomputing.
- **Links from text:** every answer and narrative stores the `trace_id`s it used (in the run's JSONL output and next
  to the narrative), so each number in a text points to its stored trace and HTML graph.
- **Change tracking:** when a resolved fact changes (e.g. a corrected EPD or a new methodology version), all results
  whose `calc_inputs` contain that fact are marked `stale`; the next request recomputes them, and the old trace is
  kept for comparison ("what changed and why").
- Traces are never edited in place: a recomputation writes a new file and a new row.

**Acceptance:** Q06 answered within 3% with a trace whose evidence cites the v3 methodology note and the W-38
FAT report; Q12 reports the three missing months of the vessel it asks about; Q13 returns Scope 1 and 2 within 3%
with a trace from the six facility files (and agrees with the Scope 1/2 note and the full-year summary).

### 5.6 Orchestrator and answer writer (steps 5-6)

1. **Route** the question (LLM, enum output): `lookup`, `reconcile`, `calculate`, `coverage`, `claim_check`,
   `narrative`. Detect entities (5.3).
2. **Gather evidence:** resolved facts and conflicts for detected entities and attributes; current documents
   first; labelled superseded/expired evidence when relevant; tool results (traces).
3. **Tool loop:** the LLM may call tools (Ollama tool calling if reliable with the chosen model; otherwise a
   JSON "plan" of tool calls executed by code), max 4 rounds.
4. **Write** the answer with the prompt `prompts/answer.md`. The context contains: resolved facts table,
   conflicts list, `trace.explain()` for each calculation, short quotes with their sources. Instructions:
   state the value, state conflicts and which source wins and why, mention gaps, cite sources in
   `[path]` form.
5. **Post-checks (code, not LLM):** every number in the answer must appear in the evidence or a trace step
   (else regenerate); every cited path must exist; no text matching a non-approved claim from the claim
   register (claim guard).

Output for scoring: JSONL as described in section 4, with `retrieved` = all evidence sources used and `traces` =
the `trace_id`s of every calculation the answer relies on (see 4c).

### 5.7 Narrative generation (the Storyteller output)

Beyond answering questions, generate short narratives from a request such as "customer statement on W-32DF
fuel efficiency for NordShip" or "Category 11 paragraph for the annual report".

- **Audience profiles** (`prompts/narrative_<audience>.md`): customer (their Scope 1, FuelEU balance),
  report/auditor (method, boundary, assumptions, uncertainty), management (headline, change, risk).
- **Content plan first:** the LLM proposes a JSON outline of claims, each claim bound to a fact id or trace step
  id. Code checks the bindings, then the LLM writes prose from the bound plan only.
- **Claim guard:** only approved claims (claim register) may appear; rejected/pending claims are blocked with
  the register's reason.
- **Traceability output:** each narrative ships with its traces (HTML graph via `tracecalc.graph.to_html`) and a
  citation list.

Evaluation: eval Q07 (rubric) plus a small set of narrative requests scored by the judge with rubrics
(correct figures, current assumptions, no unapproved claims, sources cited).

### 5.8 Consulting chat (ported from Kompass)

Besides one-shot answers (5.6) and narratives (5.7), people need to **consult** the system in a conversation:
"where does this number come from?", "what changes if we used methodology v2?", "what does this engine mean for
the customer's FuelEU balance?", "why not the questionnaire value?". Kompass
(`nordwerk/backend/src/kompass`) already does this for FuelEU results. Port it into `storyteller/chat/` and
generalise it from "FuelEU result files" to everything the system knows.

**Keep from Kompass (copy, then adapt):**

| Kompass file | What it does | Keep |
|---|---|---|
| `agent.py` | Model and tools loop; streams events (`text`, `thinking`, `progress`, `tool_call`, `tool_result`, `facts`, `repair`, `done`, `error`); round limit; rolls history back on API errors; keeps the draft with fewest citation problems | As is |
| `facts.py` | `FactBook`: every value a tool returns gets a short reference `{{F3}}`; the model writes the reference, code inserts the exact value, unit and citation marker; auto-cites numbers that match exactly one known fact | As is |
| `citations.py` | Checks every number in a reply against the cited step within the writer's rounding; lists uncited numbers; ignores years, article numbers, counts and identifiers | Extend marker grammar (below) |
| `tools.py` | Read-only tools with pydantic argument models -> JSON schema; `step_card` with origin, source, legal reference | Replace the result store, add tools |
| `config.py` | Model settings; calls Ollama through the official `anthropic` SDK (Ollama serves the same Messages API at `/v1/messages`) | Keep the Ollama path only; drop the unused Anthropic provider option (decision 9.2-5) |
| `prompts/system_prompt.md` | Number rule, "say what kind of number it is", interpretation choices, style | Rewrite for the Storyteller domain; company part from the profile |
| `server.py`, `static/index.html` | FastAPI + SSE, single page with citation side panel | Move endpoints into `api/`; the UI becomes the frontend plan's chat screen |

**What changes:**

| Kompass | Storyteller chat |
|---|---|
| `ResultStore` over FuelEU JSON files | Trace index (4c) + resolved facts (5.4) + document catalog (5.2) |
| Marker `{{result::step}}`, `{{a>b::step}}`, `{{a>b::step%}}` | Same with `trace_id` instead of result id, plus `{{fact:<entity>.<attribute>}}` for resolved facts and `[path#locator]` for quoted document text |
| `origin()`: report / assumption / default factor / constant / calculated | From `CalcStep.kind` + `Evidence.status`: current document, assumption, factor, calculated; superseded/expired only when shown as a rejected alternative, and always labelled |
| Tools: `list_results`, `get_summary`, `search_steps`, `get_step`, `explain_step`, `compare_results` | Same six over stored traces, plus `search_documents` (entity-aware retrieval, 5.3), `get_fact` (winner, alternatives, rule), `run_calc` (what-if; result stored as a trace labelled what-if, never mixed into reported totals), `completeness` (coverage of a series), `claim_status` (claim register) |
| Sessions in memory | Conversations persisted in SQLite: `conversations(id, workspace, user, title, created_at)`, `messages(conversation_id, seq, role, content_json)`, `fact_books(conversation_id, json)`; restoring a conversation restores its fact references |
| `[Focus result: id]` | `[Focus: <kind>:<id>]` for any object selected in the UI: trace, document, entity, issue or narrative |
| Runs only Kompass checks | Also the claim guard (5.6 post-check 3): no text matching a non-approved claim |

**One citation mechanism for the whole system.** The fact-reference and citation-check code from Kompass also
replaces the number post-check of the answer writer (5.6 step 5) and the narrative writer (5.7). The model writes
`{{F3}}`, and code inserts the value. There is then one implementation, and its tests cover chat, answers and
narratives.

**Prompts:** `prompts/chat_system.md` (domain rules, number rule, tool guidance), plus a short company section
generated from the profile (company name, products, segments, reporting year, active calculation modules).

**Evaluation:**
- `st_chat`: the 13 dev questions sent as single chat turns, scored with `baseline/score.py` like any run. The
  `retrieved` field is filled from the tool calls.
- Multi-turn scenarios: follow-up, "where does this come from?", what-if, the user pushing for a wrong source
  ("use the questionnaire value"), and an unapproved claim requested by sales. Checks per turn: citation report
  `ok`, the correct value cited, no unapproved claim, and the system holds to the source rule while explaining
  it. Scenarios: `eval/chat_scenarios.jsonl`, scored with `baseline/score_chat.py` (9.3).
- Report the repair rate (share of answers needing a `[Citation check]` round) and the auto-cite count per model.

**Acceptance:** `st_chat` passes at least as many checks as `st_full` on the dev questions; 100% of numbers in
final answers are cited or visibly marked unverified; all multi-turn scenarios pass with `gemma4:12b`.

---

## 6. Calculation-module generator agent (company-agnostic)

**Purpose:** turn a regulation or methodology document (FuelEU Maritime, a company's Scope 3 methodology,
GHG Protocol guidance, EU ETS maritime, CII...) into a calculation module that implements the API in 5.5,
so the system adapts to a new company by adding documents and configuration, not hand-written code.

It runs at **development time**, with human review, and uses Claude (decision 9.2-2). The FuelEU library itself
was produced this way, so it is the first worked example of the approach.

### 6.1 Pipeline

```
document --> [A Spec extraction] --> calc_spec.yaml --> (human review) --> [B Code generation] --> module
                                                                                   |
                         [C Validation loop: schema, units, DAG, tests, worked examples] <--+  (max 5 rounds)
                                                                                   |
                                                                 [D Registration] --> calc_modules.yaml
```

**A. Spec extraction** (LLM, structured output, one document section at a time, then merged):

```yaml
module: cat11_use_phase
reference: {document: "Methodology note: Scope 3 Category 11 (v3)", version: v3, date: 2025-09-30}
quantities:
  - {id: rated_power, symbol: P, label: "Rated power", unit: MW, kind: input}
  - {id: avg_load, symbol: L, label: "Average load", unit: "%", kind: input}
  - {id: hours, symbol: H, label: "Running hours per year", unit: h/yr, kind: input}
  - {id: lifetime, symbol: T, label: "Lifetime", unit: yr, kind: input}
  - {id: sfoc_at_load, symbol: SFOC_L, unit: g/kWh, kind: calculated,
     formula: "SFOC_a + (SFOC_b - SFOC_a)*(L - a)/(b - a)", reference: "section Reporting boundary and calculation method"}
  - {id: energy, unit: kWh, kind: calculated, formula: "P*1000 * L/100 * H * T"}
  - {id: fuel, unit: t, kind: calculated, formula: "energy * SFOC_L / 1e6"}
  - {id: ef_mgo, unit: tCO2/t, kind: factor, table: emission_factors}
  - {id: co2, unit: tCO2e, kind: calculated, formula: "fuel * ef_mgo", output: true}
conditions:
  - {when: "fuel includes LNG", add: "methane_slip * energy_gas / 1e6 * gwp_ch4"}
factor_tables:
  - {id: emission_factors, columns: [fuel, tco2_per_t], rows_from: "section Emission factors and fuel scenarios"}
worked_examples:            # values printed in the document, used as tests
  - {inputs: {...}, expected: {co2: ...}, tolerance_pct: 0.5, from: "section Results summary"}
open_questions:             # ambiguities for the reviewer
  - "Is SFOC interpolation linear or by curve fit?"
```

Rules for A: every quantity must quote its source sentence or equation; units are mandatory; anything the
document does not define goes to `open_questions`, never guessed.

**B. Code generation** from the reviewed spec:
- Deterministic scaffolding from a template (Inputs model, factor table loader, `compute()` skeleton with one
  `trace.record(...)` per quantity in dependency order, tests file).
- LLM fills only formula bodies and condition branches, one quantity at a time, given the spec entry, the
  dependency values' types and the `tracecalc` API.

**C. Validation loop** (all automatic; failures go back to B with the error):
1. Imports, type check (mypy), ruff.
2. Every spec quantity has exactly one `trace.record`; every `depends_on` is declared in the spec.
3. Unit consistency (pint dimensional check of each formula).
4. Worked examples reproduced within tolerance.
5. Property tests from the spec (e.g. output scales linearly with hours; non-negative).
6. **Cross-check against a reference implementation where one exists** (FuelEU: generated module vs the ported
   library on its examples). Because the ported library was also generated with Claude, the two may share a
   mistake: always add **independent** checks as well - numeric examples printed in the regulation or in official
   guidance, and hand-calculated cases reviewed by a person.

**D. Registration:** add the module to `calc/modules/`, the binding to `calc_modules.yaml`, and the reviewed
spec + validation report next to it (`spec.yaml`, `VALIDATION.md`).

### 6.2 Test cases for the generator itself

| Case | Input document | Reference for checking |
|---|---|---|
| G1 | `corpus/sustainability/methodology_note_cat11_v3.md` | `wartsilli-corpus/truth/computed_totals.json` (offline test only, never at runtime) |
| G2 | FuelEU Maritime Regulation text (Annex I, IV) | ported `fueleu` library (earlier Claude-generated version) + independent worked examples |
| G3 | `corpus/sustainability/methodology_note_scope12_operations.md` (Scope 1/2 formulas + worked example) | `truth/computed_totals.json` -> `scope_1_2` |

Success: G1 within 0.5% of the truth totals for all products and scenarios; G2 equal to the ported library on its
examples **and** to the independent worked examples (where the two disagree, the independent example decides and
the ported library is corrected too).

### 6.3 Prompts (draft, store in `prompts/codegen_*.md`)

**`codegen_spec.md`**
> You extract a calculation specification from a regulation or methodology document. Output YAML matching the
> schema below. For every quantity give id, label, unit, kind (input | constant | factor | calculated), the
> formula for calculated quantities using only ids of other quantities, and the exact sentence or equation you
> took it from. Put factor tables in `factor_tables` with their source section. Put printed numeric examples in
> `worked_examples`. If the document is ambiguous or silent, add an entry to `open_questions`; never invent a
> value, unit or formula. Schema: {schema}. Document section: {section}.

**`codegen_formula.md`**
> Implement one calculation step with the tracecalc API. Spec entry: {entry}. Already recorded steps
> (id: unit): {deps}. Write only the body that computes the value with Decimal arithmetic and calls
> `trace.record(id=..., label=..., value=..., unit=..., kind="calculated", formula=..., legal_ref=..., deps=[...])`.
> Use only the listed dependencies. Do not round. Do not add imports.

**`codegen_fix.md`**
> The generated module failed validation. Error: {error}. Relevant spec entries: {entries}. Current code of the
> failing step: {code}. Return the corrected step body only. If the spec itself is inconsistent, return
> `SPEC_ISSUE: <explanation>` instead of code.

---

## 7. Evaluation and ablation

- Each component adds a **run name**, scored with the same scorer:
  `st_catalog`, `st_entities`, `st_store`, `st_calc`, `st_facts`, `st_full`.
  Chat runs (`st_chat`) are also scored on the scenarios: `python baseline/score_chat.py st_chat`; the
  naive multi-turn baseline is `rag_chat`.
- Keep a results table in `runs/README.md`: run, date, model, checks passed, retrieval recall, citation recall,
  trap citations, judge mean, and per-question pass/fail. This is the evidence for the Demola presentation.
- **Component-level tests** that do not need the LLM:
  - catalog status recall/precision on known superseded/expired documents,
  - conflict-detection recall against the planted conflicts (offline test may read `eval/defects.json`),
  - calculation modules vs `truth/computed_totals.json` (offline test only).
- **Regression:** CI runs component tests on every commit; the full LLM eval runs on demand.
- Watch for **overfitting** to the 13 development questions: `eval/questions_heldout.jsonl` (12 questions) is reserved
  for final comparisons after each phase; never tune prompts or rules on it.

---

## 8. Phased roadmap

| Phase | Work | Acceptance |
|---|---|---|
| **0. Setup** (0.5 day) | New repo, `pyproject`, Ollama client with JSON-schema output, settings, path guard test (rule 1), copy FuelEU library into `calc/modules/fueleu/`, port its tests | FuelEU tests pass in the new repo; guard test passes |
| **1. tracecalc** (1 day) | Generalise trace/graph (5.1): `Evidence`, `Alternative`, `citations()`, JSON round-trip, graph shows status | Unit tests; HTML graph of a FuelEU example opens and shows evidence |
| **2. Catalog + entities** (2 days) | 5.2 and 5.3, retrieval with entity expansion and status labels; answer writer v0 | `st_entities` run: Q08 and Q10 pass, no trap citations; >= 10/13 |
| **3. Store + calc modules** (2-3 days) | 5.5: SQLite store, completeness checks, tools, `cat11_use_phase`, `scope12_operations`, trace storage (4c), orchestrator tool loop | `st_calc` run: Q06, Q12, Q13 pass; traces cite the right files; >= 12/13 |
| **4. Facts + rules** (2-3 days) | 5.4: extraction, source rules, conflicts, plausibility; resolved facts feed the calc input bindings | `st_facts` run: Q09 passes, Q03/Q08 answers explain the conflict and the rule; 13/13; judge >= 1.8 |
| **5. Narratives** (2 days) | 5.7: content plan, audience prompts, claim guard, trace export | Narrative rubric set passes; no unapproved claims in any output |
| **6. Codegen agent** (3-4 days) | Section 6: spec extraction, scaffolding, validation loop, G1-G3 | G1 within 0.5%; G2 matches the ported FuelEU library and independent worked examples; generated `cat11_use_phase` can replace the phase-3 one with identical eval results |
| **7. FuelEU customer story** (1-2 days) | Telemetry -> FuelEU adapter, `link_upstream` from engine trace, customer narrative | Traceable "what this engine means for your FuelEU balance" for the six vessels with voyage reports (V01, V02, V04, V09, V10, V13); telemetry gaps noted in the trace |
| **8. Consulting chat** (2-3 days; can start after phase 3) | 5.8: port Kompass into `chat/`, trace/fact/document tools, persisted conversations, extended marker grammar; switch 5.6/5.7 number checks to the shared citation code; chat endpoints in `api/` | `st_chat` >= `st_full` checks; multi-turn scenarios pass; frontend phase F1 runs against it |

Order rationale: phases 2-3 fix most baseline failures cheaply; phase 4 is the most effort; the generator
(phase 6) is built once the module API has been proven by the phase-3 modules. The chat (phase 8) needs stored
traces (phase 3) and gains its full tools with phase 4; a minimal version can be built early for the frontend demo.
The web application is planned separately in `docs/storyteller_frontend_plan.md`.

---

## 9. Risks, decisions and requests

### 9.1 Risks

| Risk | Mitigation |
|---|---|
| Local 12B model unreliable at tool calling | JSON plan fallback executed by code; keep tool count small |
| LLM extraction invents values | verbatim-in-source check; plausibility ranges; reject and log |
| Chat states a number that no tool returned | Kompass fact references + citation check with repair; unverified numbers shown greyed out in the UI |
| Overfitting to the synthetic corpus | profile-driven config, held-out questions, second synthetic company later |
| Generated calc code subtly wrong | human-reviewed spec, unit checks, worked examples, cross-check with reference implementations; independent examples, because two Claude-generated implementations can share a mistake |
| FuelEU scope assumptions misread as facts | record every assumption as an explicit `constant`/`input` step with a note |

### 9.2 Decisions to confirm with the project owner

1. New repository name and location (proposed `storyteller/` next to `wartsilli-corpus/`).
2. ~~Stronger model for the codegen agent (development time) - acceptable, or local only?~~ **Decided:** Claude is
   used for the codegen agent at development time (the FuelEU library was generated the same way); runtime stays local.
3. Whether `tracecalc` should be published as its own package (useful beyond Wartsilli).
4. Reporting date for status derivation (proposed 2025-12-31, the corpus reporting year end).
5. ~~Chat provider at runtime~~ **Decided:** the chat runs on local models (Ollama), like Kompass in practice and
   the rest of the runtime (rule 3). The Anthropic provider option in Kompass `config.py` is not ported.

### 9.3 Data delivered by the corpus repository (2026-11-15)

- **Scope 1/2 methodology note** (`corpus/sustainability/methodology_note_scope12_operations.md`, job P13): formulas,
  emission factors, a worked example for Gdansk Assembly, per-site results for six sites. Input for codegen case G3.
  Note: site values are rounded individually, so they sum to slightly different totals than stated (Scope 1: 1 tCO2e
  less, Scope 2: 2 tCO2e more) - realistic rounding that a careful system may flag.
- **Held-out questions** (`eval/questions_heldout.jsonl`, H01-H12): retrieval, version awareness, claim safety,
  reconciliation, calculations, aggregation from telemetry, knowledge capture, a FuelEU scope share, and one
  abstention question (2024 data does not exist). Use only for final comparisons, never during development.
  Score with `python baseline/score.py <run> --questions eval/questions_heldout.jsonl`.
- **Customer voyage reports** (`corpus/fleet/voyage_reports/`, six dual-fuel vessels V01, V02, V04, V09, V10, V13): per voyage the ports, the
  MRV scope label (intra-EU / EU-to-non-EU / non-EU-to-EU) and MGO/LNG consumed. Voyage fuel sums exactly to the
  telemetry totals. The FuelEU share rule (100% intra-EU, 50% to or from a non-EU port) is not stated in the
  corpus: it must come from the FuelEU module.

- **Stage-137 corpus** (2026-11-15): the full-scale corpus described in section 2, 24 planted defects, all verified
  present after generation. Calculation questions (Q06, H05, H10) are guarded: their answers are not stated in any document.

- **Chat scenarios for 5.8** (`eval/chat_scenarios.jsonl`, CS01-CS09, 27 turns): scripted conversations, each turn
  with the user message, a reference answer, machine checks, expected and trap sources, and a behaviour rubric.
  They cover follow-ups on a calculation (v3, then v2 what-if, then the difference), a user pushing for the
  questionnaire value, sales asking for the rejected claim C02, an expired EPD followed by a question with no data,
  a service report contradicting telemetry, a telemetry gap, YTD figures across the v2/v3 method change, a customer
  FuelEU scope question, and an outdated assumption in a customer email. They use planted defects not covered by
  the dev or held-out questions. Computed values (CS01, CS08) are guarded: not stated in any document.
  Run format and scoring: write `eval/results/<run>.chat.jsonl` (`{"id", "turns": [{"answer", "retrieved",
  "citation_ok"}]}`) and score with `python baseline/score_chat.py <run> [--judge]`. A naive multi-turn baseline
  is `baseline/rag_chat.py`. This is a development set; tune on it freely, the held-out questions stay reserved.

Still open, request when needed: a second synthetic company with different document conventions.
