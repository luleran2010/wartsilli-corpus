# Sustainability Storyteller: frontend plan

Version 1, 2026-11-15. Written for the session that implements the web application. It builds on
`storyteller_implementation_plan.md` (the backend plan, referred to as **BP**); section numbers like "BP 5.5" point
there. Read BP sections 0-5 first.

---

## 0. Scope

**In scope:** a web application that companies use to work with the Storyteller system:

- review documents and data issues,
- inspect calculations and their traces,
- generate, review and approve narratives,
- consult the system in a chat (BP 5.8, ported from Kompass).

Also in scope: the HTTP API layer (`storyteller/api/`) that the frontend talks to.

**Out of scope:**

- the knowledge layer, calculation modules and agents themselves (BP),
- the synthetic data (`wartsilli-corpus`).

The frontend never computes or rewrites numbers. It displays values from the API together with their citations.

**Hard rules (in addition to BP section 0)**

1. **Every number on screen is clickable back to its evidence**: a trace step, a resolved fact, or a document
   location. A number without evidence is shown greyed out, with an "untraced" badge. It is never shown as
   plain text.
2. **Status is always visible.** Superseded, expired, stale and conflicting data are labelled wherever they
   appear, not only on a details page.
3. **Humans decide, the system records.** Overrides (for example "use this EPD value"), approvals and
   rejections are explicit actions. Each one has a reason field and an audit entry. The UI never silently
   changes a resolved fact.
4. **Company-agnostic.** No Wartsilli names, colours or labels in code. Branding, terminology, segment names
   and document types come from the company profile (`GET /api/profile`).
5. **Runs on-premise.** Data and models stay local (BP rule 3). No external fonts, CDNs or analytics. Every
   asset is bundled.

---

## 1. Users and what they need

| Role | Typical person (Wartsilli) | Main tasks | Main screens |
|---|---|---|---|
| Sustainability analyst | Anna Virtanen | Prepare figures, resolve conflicts, write report text | Data issues, Calculations, Narratives, Chat |
| Head of sustainability | Heidi Nieminen | Approve narratives and claims, see headline status | Overview, Narratives (approve), Claims |
| Engineer / R&D | Petri Salo | Check that test data is used correctly, ask "what if" | Chat, Calculations, Documents |
| Sales / tender team | Jussi Koskinen | Customer statements and tender answers with safe claims | Narratives (customer), Chat, Claims |
| Auditor (read-only) | external | Follow any reported number down to the source | Calculations, trace graph, audit log |
| Admin | IT / project | Users, workspace, company profile, models | Settings |

Roles map to permissions (section 6), not to separate apps.

---

## 2. Information architecture

```mermaid
flowchart LR
    NAV["Sidebar"] --> OV["Overview"]
    NAV --> DOC["Documents"]
    NAV --> ISS["Data issues"]
    NAV --> CALC["Calculations"]
    NAV --> NAR["Narratives"]
    NAV --> CHAT["Chat"]
    NAV --> CLM["Claims"]
    NAV --> SET["Settings"]
    EP[["Evidence panel<br/>(opens from any number,<br/>on every screen)"]]
    OV -.-> EP
    CALC -.-> EP
    NAR -.-> EP
    CHAT -.-> EP
    ISS -.-> EP
```

One shared element ties the screens together: the **evidence panel**. It is a right-hand side panel, as in
Kompass, and it opens when any number, citation or status badge is clicked (section 4.1).

---

## 3. Screens

### 3.1 Overview

- **Headline cards:**
  - Category 11 total, Category 1 total, Scope 1 and Scope 2 for the reporting year.
  - Each card shows the value (clickable), the method version (for example "methodology v3"), the trend against
    the previous quarter, and a `stale` badge if an input changed.
- **Data health:**
  - Number of open conflicts, plausibility flags, coverage gaps and expired sources.
  - Each count links to the filtered Data issues list.
- **Recent activity:** approvals, overrides, new documents, narratives waiting for approval.
- **Quarter view:** year-to-date figures per quarter. It marks where the method changed (Q2 to Q3, v2 to v3), so
  the version trap is visible.

### 3.2 Documents

- **Catalog table** (BP 5.2):
  - Columns: title, type, date, version, status (current / superseded / expired, plus `status_reason`) and
    linked entities.
  - Filters: type, status, entity, folder.
- **Document view:**
  - The rendered text (Markdown/EML), or the table preview for CSV/XLSX.
  - Extracted facts are highlighted in the text. Clicking one opens it in the evidence panel.
  - A banner says when a newer version exists ("Superseded by …, open current").
- **Upload:**
  - Drag and drop files into the workspace corpus.
  - Ingestion progress is shown per step: catalog, entities, facts, store.
  - Afterwards: "new conflicts found: 2".
- No editing of documents. They are sources.

### 3.3 Data issues (review queue)

This is the human-in-the-loop part of BP 5.4.

| Issue type | Example (Wartsilli corpus) | Actions |
|---|---|---|
| Conflict | Supplier E: EPD 2.10 vs questionnaire 2.45 tCO2e/t | Accept rule winner, choose another value, mark "needs supplier contact" |
| Plausibility | Questionnaire value 2,100 "tCO2e/t" (probable kg/t) | Accept diagnosis (convert), reject value |
| Coverage gap | V20 Riga Courier: telemetry 9 of 12 months | Acknowledge, attach explanation, request data |
| Expired / superseded source in use | 2021 EPD referenced in a draft | Replace with current, keep with justification |
| Unapproved claim in a draft | "lowest lifecycle emissions in class" (rejected C03) | Remove, request claim review |

- The list is grouped by entity and sorted by impact: how many headline traces depend on the fact (BP 4c
  `calc_inputs`).
- The detail view shows all competing values side by side, each with its evidence (quote, document, date,
  status), the applied source rule and its note, and the affected calculations.
- An action creates an **override** (`POST /api/facts/{key}/override`) with a mandatory reason. Dependent traces
  become `stale`. A "recompute now" button is offered.

### 3.4 Calculations

- **Trace list** (BP 4c `calc_results`): module, headline value, unit, module version, status (current / stale),
  created, run.
- **Trace view:**
  - **Explanation** tab: the readable path from the headline down to the inputs (`trace.explain()`), each step
    with value, formula, reference and evidence.
  - **Graph** tab: interactive trace graph. Phase F2 embeds `tracecalc.graph.to_html` in an iframe, as Kompass
    does with `/graph`. A native component (Cytoscape.js) can replace it later if needed.
  - **Inputs** tab: every input with its evidence and rejected alternatives. Superseded alternatives are shown
    struck through.
  - **Compare** tab: choose another trace of the same module (for example v2 vs v3, or before vs after an
    override). Changes per step come from the API. The browser never calculates them.
- **What-if:**
  - Choose a module and override one or more inputs (for example the container load factor).
  - The backend runs it (`POST /api/calc/run`) and stores it as a separate trace labelled "what-if". It is
    never mixed into reported totals.
- Export: trace JSON, HTML graph, CSV of steps.

### 3.5 Narratives

The workflow follows BP 5.7.

1. **Request:**
   - Audience (customer / report / management), topic, entities (for example W-32DF and NordShip), length and
     language.
   - Templates come from the profile, for example "Category 11 paragraph for the annual report" or "Customer
     statement on engine efficiency".
2. **Content plan review:**
   - The proposed claims are listed, each bound to a fact or trace step.
   - The user can remove claims, reorder them, or add one from the evidence panel ("use this value").
   - Unapproved claims are blocked, with the claim register's reason.
3. **Draft:**
   - The prose with clickable numbers (the same `CitedText` component as the chat).
   - A side list of all sources used, and a warnings box (stale inputs, assumptions, synthetic sources).
4. **Review and approve:**
   - Comments per paragraph, request changes (regenerate with instructions), approve.
   - Approval freezes the narrative together with the trace ids it uses.
5. **Export:**
   - Markdown, DOCX and PDF.
   - An optional appendix lists the sources and calculation steps, so auditors can follow any number.
- **Narrative list** with status: draft, in review, approved, outdated. "Outdated" means an approved
  narrative's traces became stale. It is shown with a "regenerate" action and a diff.

### 3.6 Chat (consulting)

The chat is ported from the Kompass page (`kompass/static/index.html`) and its interaction model. Backend:
BP 5.8.

- **Conversation list:**
  - Left column: the user's conversations, with title, date and pinned items.
  - New chat. Conversations are stored per user (BP 5.8 persistence), not only in the browser.
- **Message stream:**
  - Server-sent events from `POST /api/chat`.
  - Event types as in Kompass: `text`, `thinking`, `progress`, `tool_call`, `tool_result`, `facts`, `repair`,
    `done`, `error`.
  - Text is shown as it arrives. `{{F3}}` references show a placeholder chip until the `facts` event resolves
    them.
- **Tool activity line:**
  - Collapsible, for example "Looked up 2 calculations, read 1 document".
  - Hidden by default, open for engineers and auditors (user preference).
- **Citations:**
  - Every number in the final answer (`done.text` with markers) is a clickable chip that opens the evidence
    panel.
  - Document citations open the document view at the location.
  - If `done.ok` is false, the uncited numbers are shown greyed out, with a note "not verified against a
    source".
- **Focus:**
  - A selector above the input: "Ask about…" any trace, document, entity or narrative.
  - Also set automatically when the chat is opened from another screen ("Ask about this calculation" button on
    the trace view, document view, issue detail and narrative draft).
  - Sent as `focus` with the message.
- **Suggestions:**
  - Starter questions from the profile, plus context-specific ones for the focus object, for example "Where does
    this number come from?", "What changes with methodology v2?", "What does this mean for the customer's
    FuelEU balance?".
- **Hand-offs:**
  - "Turn this answer into a narrative" (pre-fills the narrative request with the cited facts).
  - "Open as issue" (when the user disagrees with a value, this creates a review item with the conversation
    link).
- **Model selector:** only for admins or in development mode, as in Kompass `/api/models`.
- **Feedback:** thumbs up/down with an optional comment, stored with the message for evaluation.

### 3.7 Claims

- Claim register view: id, text, status (approved / pending / rejected), reason, owner, and where it is used
  (narratives, drafts, chat answers).
- Approve and reject are limited to the head of sustainability role. The reason and evidence are mandatory.
- Search by text, so sales can check a phrase before using it.

### 3.8 Settings

- **Workspace:** company name, reporting date, language, logo and colour (branding only).
- **Company profile editor** (BP profile YAML):
  - Structured forms for source rules (precedence lists), plausibility ranges, entity aliases (merge and split),
    document type rules and segment names.
  - Each change is validated by the backend and versioned. Changes that affect resolved facts show their impact
    before saving ("3 facts would change winner").
- **Calculation modules:** the list with version, reference document and validation report (`VALIDATION.md`
  from BP 6.1 D). The code generator review screen (spec and open questions) is a later phase (F6).
- **Models:** local chat and embedding model names (Ollama), read-only for non-admins. There is no cloud model
  option (BP decision 9.2-5).
- **Users and roles.**
- **Audit log:** every override, approval, profile change and upload, with who, when, what, why and links.
  Filterable and exportable (CSV).

---

## 4. Shared components

### 4.1 Evidence panel

Opened from any clickable value. It shows, depending on the target:

| Target | Content |
|---|---|
| Trace step (`{{trace_id::step_id}}`) | Label, value, unit, kind, formula, reference (article or methodology section), evidence list (source, locator, status, date, quote), alternatives with rejection reasons, depends-on and used-by steps (clickable), "open graph", "ask in chat" |
| Resolved fact (`{{fact:key}}`) | Winning value with evidence, competing values, applied rule, override history, dependent traces |
| Document location (`[path#locator]`) | Document title, status, date, the quoted passage highlighted, "open document" |
| Change between traces (`{{a>b::step}}`) | Both values and the change, with links to both traces |

The panel keeps a back-stack, so a user can walk headline → input → document and return.

### 4.2 `CitedText`

Renders text that contains citation markers (Kompass marker grammar, extended in BP 5.8):

- `{{trace_id::step_id}}`, `{{a>b::step_id}}`, `{{a>b::step_id%}}`, `{{fact:key}}`, `[path#locator]`.
- The value written before a marker becomes the chip text. The marker itself is never shown.
- Chip colour shows the evidence status: current, assumption, stale, or unverified (from the citation report).
- Used in chat answers, narrative drafts and exported HTML.

The marker grammar lives in **one** shared definition, tested against the backend checker's examples. A
mismatch between how the backend checks citations and how the frontend renders them would mean a number is
shown as cited without having been checked.

### 4.3 Others

- `StatusBadge` (current / superseded / expired / stale / conflict / what-if / synthetic)
- `EntityChip` (canonical id plus alias tooltip)
- `ValueCell` (number formatting by locale with unit; never re-rounds beyond the value the API sends)
- `DiffView` (narrative versions, trace comparisons)
- `AuditButton` (every action with a mandatory reason)
- `JobProgress` (ingestion, recompute and narrative generation through SSE)

---

## 5. API contract (`storyteller/api/`, FastAPI)

The frontend uses only these endpoints. The OpenAPI schema is generated from pydantic models, and the TypeScript
client is generated from it (`openapi-typescript`). Types are never written by hand.

| Area | Endpoints |
|---|---|
| Session | `GET /api/me`, `POST /api/auth/login`, `POST /api/auth/logout` |
| Workspace | `GET /api/profile`, `PUT /api/profile/{section}` (validate, then preview impact, then save), `GET /api/profile/history` |
| Overview | `GET /api/overview` (headline cards with trace ids, health counts, activity) |
| Documents | `GET /api/documents?type&status&entity`, `GET /api/documents/{id}` (content, facts, status), `POST /api/documents` (upload), `GET /api/jobs/{id}/events` (SSE progress) |
| Entities | `GET /api/entities?type&q`, `GET /api/entities/{id}` (aliases, linked documents, facts, traces) |
| Facts and issues | `GET /api/issues?type&status&entity`, `GET /api/issues/{id}`, `GET /api/facts/{key}`, `POST /api/facts/{key}/override`, `POST /api/issues/{id}/resolve` |
| Calculations | `GET /api/calcs?module&status`, `GET /api/calcs/{trace_id}` (trace JSON), `GET /api/calcs/{trace_id}/explain`, `GET /api/calcs/{trace_id}/graph` (HTML), `GET /api/calcs/compare?a&b`, `POST /api/calc/run` (what-if), `POST /api/calcs/recompute` |
| Evidence | `GET /api/evidence?marker=` (one endpoint that resolves any marker to evidence panel content) |
| Narratives | `GET/POST /api/narratives`, `POST /api/narratives/{id}/plan`, `PUT /api/narratives/{id}/plan`, `POST /api/narratives/{id}/draft` (SSE), `POST /api/narratives/{id}/comments`, `POST /api/narratives/{id}/approve`, `GET /api/narratives/{id}/export?format=md\|docx\|pdf` |
| Chat | `GET /api/conversations`, `POST /api/conversations`, `GET /api/conversations/{id}`, `DELETE /api/conversations/{id}`, `POST /api/chat` (`{conversation_id, message, focus?}`, SSE, Kompass events), `POST /api/chat/feedback`, `GET /api/models` |
| Claims | `GET /api/claims`, `POST /api/claims/{id}/decision` |
| Audit | `GET /api/audit?actor&type&from&to`, `GET /api/audit/export` |

- **Streaming:** use `fetch` with a readable stream for POST endpoints, because `EventSource` only supports GET.
  Kompass already does this. Reconnect is not needed for chat. Job progress (GET) uses `EventSource`.
- **Errors:** RFC 7807 problem JSON. Shown as toasts or inline, never silently swallowed.
- **Concurrency:** one active answer per conversation (Kompass `session.lock`). The UI disables the input while
  a turn runs, and offers "stop", which aborts the fetch and makes the backend close the generator.

---

## 6. Security and multi-company use

- **Workspace = one company:** its own corpus folder, profile, SQLite stores, traces and conversations.
  - One installation can host several workspaces (for example `wartsilli` and a second test company). Most real
    deployments will be one company on-premise.
  - Every API path is scoped to the current workspace on the server side.
- **Authentication:**
  - Phase F1: local accounts (hashed passwords, httpOnly session cookie, CSRF token).
  - Later: OIDC (Azure AD / Entra ID), which most target companies already use.
- **Permissions:**

  | Action | analyst | head | engineer | sales | auditor | admin |
  |---|---|---|---|---|---|---|
  | Read everything in workspace | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
  | Upload documents | ✓ | ✓ | ✓ |  |  | ✓ |
  | Override facts, resolve issues | ✓ | ✓ |  |  |  |  |
  | Create narratives, chat | ✓ | ✓ | ✓ | ✓ | chat only |  |
  | Approve narratives, decide claims |  | ✓ |  |  |  |  |
  | Edit profile, users, models |  |  |  |  |  | ✓ |

- **No secrets in the frontend.** All models run locally on the server; no API keys are needed.
- Uploaded files are stored as received and never executed. Size and type limits apply.

---

## 7. Technology

| Concern | Choice | Why |
|---|---|---|
| Framework | **Vue 3 + TypeScript + Vite** | Familiar to the project owner; small bundle; good for on-prem |
| State / data | Pinia (UI state), TanStack Query for Vue (server data, caching, invalidation after overrides) | Overrides invalidate traces and issues in one place |
| Routing | Vue Router | One route per screen; evidence panel state in the URL query (`?ev=<marker>`) so links can be shared |
| UI components | PrimeVue (unstyled mode plus own tokens) or Naive UI | Data tables with filter and sort, tree, splitter; themeable without default look |
| Charts | ECharts (bundled) | Quarter trends, coverage timelines |
| Trace graph | iframe of `tracecalc.graph.to_html` (F2); optional Cytoscape.js later | Reuse what exists |
| Markdown | markdown-it plus DOMPurify | Rendering documents and answers safely |
| Export | Backend (python-docx, WeasyPrint) | One implementation for UI and API users |
| i18n | vue-i18n; English first, Finnish strings later | Profile language |
| Tests | Vitest (components, marker parser), Playwright (end-to-end against a mock API that replays recorded SSE streams) | Deterministic tests without a model |
| Packaging | Docker Compose: `api` (FastAPI + uvicorn), `web` (nginx serving the built app, proxy `/api`), `ollama` | One command to run on-prem |

Design direction: calm, dense, document-like (tables and text, not decorative cards). Light and dark themes, as
in Kompass. WCAG 2.1 AA contrast. Full keyboard navigation for tables and the evidence panel. Status is never
shown by colour alone (badge plus icon plus text).

Repository: `storyteller/web/` inside the backend repository (one repository, one version). The API package is
`storyteller/src/storyteller/api/`.

---

## 8. Phased roadmap

The phases depend on the backend phases (BP section 8). The **mock API** (fixtures recorded from the Wartsilli
corpus) lets frontend work start before the backend phases are finished.

| Phase | Work | Needs backend | Acceptance |
|---|---|---|---|
| **F0. Skeleton** (1 day) | Vite app, routing, layout, theme tokens, generated API client, mock API with fixtures, Playwright setup | none | App runs against mock and real API; CI builds and tests |
| **F1. Chat** (2-3 days) | Port Kompass page: conversation list, SSE stream, `CitedText`, evidence panel (trace steps), focus, suggestions, feedback; local login | BP phase 8 minimal (chat over stored traces) | A user asks Q06 and clicks every number down to the FAT report and methodology note; uncited numbers greyed out |
| **F2. Calculations and documents** (2-3 days) | Trace list and view (explanation, graph iframe, inputs, compare), document catalog and view, status badges, "ask in chat" hand-offs | BP phases 2-3 | Auditor walk-through: Scope 1/2 total down to the six facility files without leaving the app |
| **F3. Data issues** (2-3 days) | Review queue, competing values view, overrides with reasons, stale propagation, recompute, audit log | BP phase 4 | All planted conflicts in the corpus appear as issues; an override marks dependent traces stale and the overview updates |
| **F4. Narratives** (3 days) | Request, content plan review, streaming draft, comments, approval, export, outdated detection | BP phase 5 | Customer statement for W-32DF / NordShip approved and exported as DOCX with a source appendix; a rejected claim cannot be added |
| **F5. Overview, claims, settings** (2-3 days) | Overview cards and health, claim register, profile editor with impact preview, users and roles, upload with job progress | BP phases 2-5 | New company workspace set up from an empty profile without touching code |
| **F6. Codegen review** (2 days, later) | Spec review UI for BP section 6: quantities, formulas, open questions, validation report, approve module | BP phase 6 | A reviewer answers open questions and registers the generated module from the UI |

Chat comes first. It is the most visible feature for the Demola presentation, and it already works in Kompass,
so it is the fastest path to a demo on the Wartsilli corpus.

---

## 9. Testing and evaluation

- **Unit:** the marker parser and `CitedText` are tested against the backend checker's examples (shared fixture
  file in the repository); number formatting; permission guards.
- **End-to-end** (Playwright, mock API):
  - the chat stream with a repair event,
  - clicking a citation down three levels,
  - override with reason and the stale badge appearing,
  - narrative approval and export,
  - role restrictions (sales cannot approve).
- **Real-model smoke test** (manual, before demos): the 13 dev questions asked in the chat UI; every final answer
  has `ok = true` or visibly greyed-out unverified numbers.
- **Usability:** a 30-minute task test with 3-5 people (Demola team members, ideally someone from the company):
  "find where the reported Category 11 total comes from", "resolve the Supplier E conflict", "prepare a
  customer statement". Note time and errors.

---

## 10. Decisions to confirm

1. UI component library: PrimeVue (unstyled) or Naive UI.
2. Authentication for the first company pilot: local accounts or OIDC from the start.
3. Export formats needed by the company: DOCX and PDF, or PDF only.
4. Whether auditors get their own read-only accounts or exported trace packages.
5. Interface languages: English only, or Finnish as well.
