## 1. Abstract and report scope

Health-insurance pre-authorisation requires a structured request, the relevant policy wording, a defensible interpretation and an accountable decision. This project implements a synthetic internal workspace linking hospital accounts staff with an insurer-side claims reviewer. It combines a same-origin browser interface, authenticated FastAPI services, durable PostgreSQL records, Redis/ARQ asynchronous jobs, bounded LangGraph execution, hybrid policy retrieval and a local Ollama assessment model. Human decisions can authorize narrowly guarded reuse; the model itself cannot create authorization or retrain from its own outcomes.

The current system includes two roles, claim submission, clarification and resubmission, an AI-generated factual case summary, an approval/rejection/information recommendation, manual decisions, explicit human acceptance of a suggestion, reusable-decision management, automatic equivalent-case outcomes and override/revocation. A separate traffic generator simulates hospital and reviewer activity through the real APIs and local model, while Prometheus, Grafana and Jaeger expose operational behavior.

The core serving profile uses Qwen3 4B Q4_K_M, a 4096-token context, 512-token output cap, disabled thinking, one global inference slot and a disabled host prompt snapshot cache. Application containers run under Docker Engine in Ubuntu WSL, with Ollama on Windows. The implementation is constrained to a frozen single-policy corpus and synthetic cases. Exact material facts, active policy-version matching, evidence digests and exception gates narrow the scope of automatic reuse.

Retained November 17 measurements found that a one-worker eight-user v1 workload completed 61 assessments without observed error at approximately 0.310 assessments/second, with p95 23 seconds and p99 25 seconds. Sixteen users saturated the p95 target at 47 seconds. A matched three-worker run produced one degraded assessment among 52 and no throughput benefit. A user-shortened five-minute v1 stability run completed 56 assessments without errors, with 34 automatic approvals and all 20 exception scenarios routed to review. A later v2 automated workflow cycle submitted ten claims, assessed eleven revisions and exercised both automatic approval and automatic rejection. Ninety selected regression checks were rerun successfully on November 25 using local fixtures.

The evaluation deliberately distinguishes successful implementation from production readiness. The v2 summary prompt has functional acceptance, but the earlier capacity matrix is not re-established for it. The semantic held-out fixture has only four examples and 50% positive recall. A five-minute run cannot establish long-duration reliability. Later demonstrations stopped on the RAM reserve, including one that generated zero claims despite a misleading launcher message. The revised launcher adds preflight checks, first-submission confirmation and explicit status reporting. These failures and corrections are part of the project evidence rather than excluded inconvenient outcomes.

### Document control

| Item | Report convention |
| Report date | 25 November 2026, Asia/Calcutta |
| Source baseline | Commit 12cb316 on codex/internal-policy-desk, plus this documentation-only report |
| Measurement dates | Primarily 17 November; startup/visibility follow-up on 20 November |
| Current regression verification | 90 selected checks passed on 25 November; no project services started for report preparation |
| Intended audience | Faculty evaluators, maintainers and technical reviewers |
| System scope | Single configured insurer/product version, public synthetic accounts and fictional requests |
| Interpretation | Source-grounded implementation report; not an insurer authorization, clinical validation or production certification |

## 2. Introduction, motivation and engineering objectives

### Problem statement

A hospital worker needs to present an intended admission or procedure for pre-authorisation. An insurer reviewer needs enough structured facts to locate the applicable policy clauses, recognize missing or exceptional circumstances, and record an accountable decision. Repeating this process across similar cases introduces operational duplication, but similarity by itself is not a safe basis for copying outcomes. An acceptable system must preserve evidence and distinguish policy research, advisory recommendations, human decisions and authorized automatic reuse.

The technical challenge is therefore broader than displaying an AI answer. The application must provide a usable workflow, keep slow inference outside the request handler, maintain consistent revisions under concurrent actions, avoid ownership leaks, bound resource use on a laptop and expose evidence when throughput or latency degrades. This makes the project an ML-system design exercise as well as a workflow application.

### Objectives and acceptance mapping

| Objective | Implemented mechanism | Evidence or practical limit |
| O1: structured hospital intake | Validated claim contract and role-specific form | Browser and API acceptance; sample-fill convenience |
| O2: accountable insurer review | Human review, clarification, reasons, revisions and history | PostgreSQL concurrency and ownership checks |
| O3: grounded local AI assistance | Hybrid retrieval, verifier, schema-constrained Ollama assessment | Grounded/outage acceptance; imperfect prose retained separately |
| O4: controlled reuse | Human-authorized precedents plus semantic and exact-fact gates | Automatic approval/rejection, revocation and override checks |
| O5: resource-aware operation | One inference slot, queue cap, model limits and RAM guard | Stable memory probe; retained guard stops |
| O6: operational observability | Metrics, dashboards, traces and persisted run steps | Live target/dashboard/trace acceptance |
| O7: scaling analysis | Matched worker experiment, staged saturation and recovery | No demonstrated benefit from three workers on this model budget |
| O8: reproducible demonstration | Independent manual review and manually triggered traffic | PowerShell 5.1 controls, isolated run fixtures and cleanup |

### Stakeholder value and boundaries

Hospital Staff gain a consistent intake and response channel. Claims Reviewers gain a case summary, recommendation, citations and traceable controls over reuse. Operators gain visibility into processing outcomes, queues, provider behavior and resource pressure. Faculty can examine the relationship between design choices and measured constraints rather than assess only an interface screenshot.

These are demonstrated workflow benefits, not measured reductions in a real hospital's turnaround or claims cost. No production organization supplied patient records, reviewers or operational baselines. The project does not estimate real-world denial accuracy, financial savings, diagnostic correctness or regulatory compliance. All evaluation scenarios are synthetic, and real insurer integration is excluded.

### Development method

Implementation progressed through explicit checkpoints: scope, authentication/migrations, workflow, grounded model assessment, precedent eligibility and integration, deployment/telemetry, multiworker readiness, capacity experiments and handover. Later iterations added role shortcuts, valid sample data, reviewer summaries, simulated workflow traffic and clearer startup/status reporting. Evidence was retained at each stage rather than replacing earlier failures with only the final favorable run.

The report combines source inspection, executable regression fixtures, deployed API/browser evidence and recorded performance artifacts. Current source determines what is implemented; measurements are attributed to the exact workload and date. Historical Linux/Podman and stub-provider documents remain useful background but do not override the active Windows/Ollama profile. The November 25 regression rerun checks the selected code paths without claiming that every historical live experiment was repeated that day.

## 3. Technical foundations, design rationale and requirements

### Retrieval-grounded generation and semantic representations

Retrieval-augmented generation couples generated text with external retrieved information. Lewis et al. motivate this approach for knowledge-intensive tasks where provenance and updating stored knowledge are important concerns. This project adopts the architectural idea, using a local policy index and a separately served model; it does not reproduce that paper's end-to-end training procedure or benchmark results. [T1]

Sentence-BERT illustrates how sentence embeddings permit semantic comparison through vector similarity. Here, normalized embeddings are used for both policy retrieval and candidate precedent comparison. Their role is to retrieve related descriptions, not to decide whether two claims have identical coverage eligibility. [T2]

The actual encoder is sentence-transformers/all-MiniLM-L6-v2. Its model card describes a 384-dimensional representation for sentences/short paragraphs and a default truncation boundary at 256 word pieces. The repository uses normalized float32 vectors. Long passages can lose information under truncation; chunking and complementary keyword retrieval remain important. [T3]

### Why combine dense search, keywords and rules?

Semantic retrieval helps with paraphrases, while BM25 preserves sensitivity to exact policy terminology and clause wording. Reciprocal-rank fusion combines their orderings without requiring their raw score scales to be comparable. Direct clause lookup provides a further exact path. The application then checks evidence completeness and supported policy conditions independently of the model's fluent response.

This separation prevents semantic similarity from being treated as authorization. The same procedure description can occur in cases with different waiting-period tenure, requested room, declared conditions, amount or policy evidence. These differences are represented as explicit structured facts. The current implementation conservatively requires exact equality rather than relying on a language model to infer material equivalence.

### Core computations

For normalized embeddings, semantic similarity is computed as the vector dot product: similarity(q, p) = sum(q[i] * p[i]). This is equivalent to cosine similarity when both vectors have unit norm. The precedent threshold 0.72 is a calibrated similarity cutoff, not a 72% probability of identical coverage.

Hybrid retrieval uses RRF(chunk) = sum(1 / (60 + rank)) over its dense and sparse rankings. An exact query-token containment bonus of 0.05 is added where applicable. This is a ranking heuristic; its score is not a confidence estimate or calibrated probability.

Timing is separated conceptually as end-to-end assessment = queue wait + worker processing + persistence/polling visibility. Worker processing itself includes graph execution, waiting for the inference slot and model interaction. Different instrumentation boundaries explain why a provider percentile and a worker percentile answer different questions. Percentiles of component distributions cannot simply be added to reconstruct the end-to-end percentile.

### Design alternatives and tradeoffs

| Concern | Selected design | Tradeoff |
| Frontend | Static HTML/CSS/JavaScript served by API | Small deployment footprint; fewer UI abstractions than a large frontend framework |
| Expensive processing | Redis/ARQ asynchronous workers | Responsive API; introduces dispatch and reconciliation concerns |
| Durable state | PostgreSQL | Concurrency and transactions; more operational setup than a local file store |
| Agent control | Explicit bounded LangGraph | Visible state transitions; graph labels do not imply autonomous clinical reasoning |
| Retrieval store | Local FAISS plus BM25 | Efficient small-corpus operation; versioning/ingestion remain application responsibilities |
| Inference | Local Ollama | No paid inference dependency; laptop RAM/VRAM bound capacity |
| Scaling | Replicable workers plus one shared inference slot | Protects model budget; replicas cannot multiply GPU capacity |
| Reuse | Human precedent library | Reviewable and revocable; narrow exact matching lowers coverage |
| Monitoring | Prometheus, Grafana, OpenTelemetry/Jaeger | Useful aggregate and per-request evidence; telemetry is not a transaction ledger |

### Functional and nonfunctional requirements

Functional requirements include login and roles, hospital-scoped cases, structured intake, asynchronous assessment, evidence display, human approval/rejection/clarification, revision-safe resubmission, explicit reusable decisions, automatic eligible outcomes, prospective disable and human override. Demo convenience features must use the same authentication and business APIs rather than bypassing controls.

Nonfunctional requirements include bounded processing, visible failures, persistent history, repeatable deployment, useful latency percentiles, resource guards, model-version attribution and honest reporting of incomplete tests. The configured initial targets are machine p95 <= 30 seconds, p99 <= 60 seconds and unexpected assessment errors below 1% at the declared sustainable workload; API p95 <= one second and p99 <= two seconds. Long-duration reliability was not established because the required soak was explicitly shortened to five minutes.

### Requirements traceability approach

Each major control has a code location and an evidence family: security tests for identity/ownership, workflow API/browser checks for revisions and decisions, model/precedent fixtures for eligibility, deployment telemetry smoke for visibility, raw Locust artifacts for capacity and traffic-runner summaries for synthetic workflow coverage. A passed status in one family does not imply a pass in another: readiness is not throughput, functional model output is not clinical accuracy, and a started process is not evidence of generated load.
