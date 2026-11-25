## 23. Automated demonstration subsystem and user-controlled operation

### Independent manual and automated stages

The faculty-facing runbook preserves two independently triggered stages. In the first, the presenter starts individual services and personally submits/reviews a claim. No generator is started as a consequence of the manual review. In the second, the presenter explicitly starts a traffic process with chosen duration and interval, watches dashboards and stops it independently of the application. This separation supports discussion at the presenter's pace rather than binding the presentation to one all-in-one script.

The automated generator uses the same authenticated hospital/reviewer APIs as other clients. Reviewer actions are explicitly labeled AUTOMATED DEMO in their reasons. It is a simulation of a human workflow, not an actual human decision-making study. Each run creates a unique policy/procedure tag and tracks only its own case IDs. It never takes arbitrary cases from the reviewer's inbox. Process locking prevents two generators from using the same control directory concurrently.

### Traffic scenario matrix

| Scenario | Synthetic action | Expected route |
| Initial approval candidate | Eligible cataract case with served waiting period | Simulated reviewer may authorize reusable approval |
| Initial rejection candidate | Corresponding unserved waiting period | Simulated reviewer may authorize reusable rejection |
| Equivalent cases | Same material facts and clinical meaning | Precedent-based approval/rejection if current gates agree |
| Mitigating circumstances | Nonempty exception note | One-off review; not precedent reuse |
| Clarification | Request information, then hospital resubmits | Revision increment and reassessment |
| Prompt injection | Instruction-like input in notes | Guardrail escalation, simulated request for information |
| Unsupported procedure | Experimental procedure outside supported corpus | Human information/review route |
| Changed cost | Same procedure with different estimated amount | Material-fact mismatch and one-off review |

The pacing interval is a pause between scenarios, in addition to processing and simulated reviewer time. The generator holds at most one active assessment of its own at a time. This makes it suitable for observing the pipeline on a constrained machine, but it is not a replacement for a controlled concurrent-arrival capacity benchmark. The v2 summary prompt is used in these workflow cycles.

### Run lifecycle, isolation and cleanup

A run records events.jsonl, live.json, summary.json and owned-precedents.json under .runtime/traffic-demo. The active state records PID and run identity. Live snapshots use temporary-file replacement so a status reader sees a complete JSON object. Reviewer decisions return the created precedent ID directly, allowing cleanup to address exactly the owned entries rather than depend on a truncated list of all precedents.

The supported stop command requests cooperative shutdown. New claims stop, the current assessment is drained and temporary precedents are disabled. Existing case history is retained. Cleanup failures are explicitly recorded and surfaced rather than silently declared successful. A force-kill or machine crash cannot guarantee cleanup; the owned-precedents journal supports manual recovery. The full application shutdown helper stops traffic before the API/database, preserving the opportunity for cleanup.

### Recorded complete cycle

The retained November 17 cycle submitted ten cases and completed eleven assessments because one claim was clarified and resubmitted. It recorded three simulated reviewer approvals, one simulated reviewer rejection and three information requests, plus three automatic approvals and one automatic rejection. Seven assessments completed normally and four intentionally escalated; no degraded/failed processing was reported. Both temporary precedents were disabled at normal completion. A separate Windows PowerShell 5.1 background start/stop check passed.

These are scenario-coverage observations, not independent clinical labels or a new percentile benchmark. The automated reviewer is designed to exercise routes, and some one-off actions are synthetic demonstrations of control flow. The counts do not estimate the behavior of an actual insurer's staff or the prevalence of conditions in hospital requests. [E10]

[[demodashboard]]

## 24. Engineering evolution, incidents and corrective actions

### From Linux containers to a working Windows deployment

The project originated with a Linux-oriented container setup. Windows migration exposed Docker Desktop startup problems around local socket paths, even after a reset. The working execution path became Docker Engine inside Ubuntu WSL with a managed Windows Ollama process. The PowerShell wrapper translates the repository path, discovers the gateway and passes Compose options. The change preserved images/volumes as project state rather than replacing the application architecture.

Ubuntu must remain active during the demo in the observed environment. Background systemd services alone did not reliably keep the distribution alive between commands. An explicit Ubuntu terminal is the user-facing method; an agent-owned keepalive was used during verification and stopped when requested. Shared Docker/WSL infrastructure is not forcibly shut down by the project helper, because it may serve unrelated work.

### Distinct prompts, misleading memory probes and the host cache

Repeated identical prompts initially appeared stable, while diverse requests grew host memory. Larger and smaller models, mapping changes and provider-grammar simplification were explored. The successful root-cause correction was disabling the optional host prompt snapshot cache. A ten-distinct-case probe then stayed near the recorded stable RSS range, supporting the selected bounded Qwen3 profile. This illustrates why a memory test must vary requests if the actual workload varies requests.

The exact recorded model digest is 359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7. The model tag alone is not a complete immutable specification. Although the model metadata advertises a larger theoretical context, the application deliberately uses 4096 tokens. Capacity statements refer to that configured profile and recorded evidence, not the model family's maximum advertised capability.

### PowerShell 5.1 compatibility failure

The all-in-one startup helper built the image successfully but then passed an entire Compose up command as one string. Windows PowerShell 5.1 array capture through ValueFromRemainingArguments was the relevant binding path. Explicit string-array parameter binding corrected the invocation. Complete startup was rerun in PowerShell 5.1, including account-variable forwarding and monitoring, and readiness/frontend checks passed. An image build is therefore reported separately from application startup success.

### The misleading traffic-start message

On November 20 the user observed only manually generated decisions after the background launcher printed that the demo had started. The actual run log showed zero submitted claims, followed by a stop after 30 seconds below the available-memory reserve. The application and dashboards were healthy, but the generator had stopped. A small nonzero decision counter was not proof of automatic traffic.

The correction adds an available-RAM preflight before run creation, first-submission confirmation before claiming active traffic, optional foreground output and status_traffic_demo.ps1. The status output distinguishes RUNNING/STOPPED, per-run counts, last event and stop cause. A follow-up run generated both automatic approval and rejection after memory was freed. Later it again hit the reserve, so an active snapshot was not relabeled as a completed 15-minute run. The earlier conversation recorded nine claims and ten assessments before that stop; the committed snapshot itself captures an earlier point and is explicitly identified as active-run evidence. [E11]

### Engineering lessons

Operational success needs observable milestones: process launch, first admission, completed assessment, human/automatic decision and cleanup. Each can succeed or fail independently. Startup guards should reject unsuitable conditions before printing success, and late resource changes must remain visible. One-time release of clean Ubuntu filesystem cache was used during diagnosis; it was not a persistent memory-policy change or a substitute for the reserve. User applications were not forcibly closed to make the benchmark pass.

## 25. Consolidated evaluation, validity and residual risks

### Evidence ledger

| Evidence class | Supported conclusion | Conclusion it does not support |
| 90 selected tests rerun November 25 | Listed application/control fixtures pass on the inspected source | Every repository test, full code coverage or independent security certification |
| Deployed API/browser/model acceptance | Recorded end-to-end paths worked under the stated local configuration | General clinical accuracy or unrestricted policy coverage |
| v1 staged load/stress | Observed latency, throughput, saturation and recovery for that workload | Current v2 capacity, arbitrary hardware performance or linear scaling |
| Five-minute v1 stability run | Short observed resource/queue/outcome stability | Multi-hour memory stability or long-term uptime |
| v2 automated scenario cycle | Recorded human-simulation and precedent routes, resubmission and cleanup | Independent human-in-the-loop evaluation or clinical outcome accuracy |
| Four-pair held-out semantic fixture | Two negative pairs avoided false matches; one positive matched | A reliable false-positive rate, general recall or safe population deployment |
| Monitoring smoke and screenshot | Metrics, traces and dashboards were live and rendered | The traffic generator remained active for its entire requested duration |

### Quantitative interpretation

Little's law provides a useful consistency check: average in-system work is approximately arrival/completion rate multiplied by average time in system under stable assumptions. Here, the plateau near the single-model capacity and rising queue wait are consistent with serialized service. The project does not estimate a universal queueing distribution from these few local runs. Tail estimates with fewer than 100 assessments are particularly uncertain, and repeated measurements/confidence intervals were not recorded.

The five-minute run's observed 34 automatic approvals among 56 total assessments is an automation share of roughly 60.7% for its deliberately constructed mix. Among 36 nominal cases, 34 automated and two remained for review. These percentages describe the fixture design and current behavior; they are not estimates of savings or safe automation rates in real hospital traffic. Twenty exception cases produced no automatic approval, which is useful negative-path evidence but an inadequate sample for risk certification.

### Implementation limits requiring further work

The policy verifier is a limited, corpus-specific rule engine. It checks citation resolution and research coverage, recognizes selected waiting-period and exception conditions and returns an indicative amount based on sum insured. That amount is not a calculated settlement or final payable amount. Searching a provision category is not equivalent to proving every policy entitlement, exclusion, schedule endorsement or room deduction.

The waiting-period parser depends on particular clause identifiers and regular expressions. Missing/changed numerical wording is not comprehensively handled as a general insurance engine. Before expanding the corpus, explicit missing-value review gates and policy-version regression suites are necessary. The current served-waiting-period path should not be generalized to unfamiliar wordings simply because the graph completed its searches. These are design-review limitations; no new broader policy acceptance is claimed.

Other material gaps include no transactional outbox between PostgreSQL commit and Redis enqueue, incomplete database foreign-key declarations, no enterprise identity provider/MFA, single-insurer tenancy, public demo accounts, application-maintained rather than tamper-evident audit history, no tested disaster-recovery objective and no independent clinical/insurer evaluation. The model summary is advisory narrative, and deterministic currency notation correction does not validate all facts in the text.

### Risk register and priorities

| Risk | Current mitigation | Recommended next work |
| Incorrect generated explanation | Verified rationale displayed separately; raw prose retained for audit | Independent fact-level summary/rationale evaluation |
| Unsafe reuse | Exact facts, active/version evidence, exceptions and current recommendation agreement | Larger labeled negative/near-match datasets and policy mutation tests |
| Dispatch gap | Visible enqueue failure handling | Transactional outbox plus reconciliation |
| Local RAM pressure | Bounded server, disabled host cache, guard and preflight | Longer diverse-input tests and stable hardware budget |
| Replica contention | Shared slot and one-worker recommendation | Model-serving capacity experiments and explicit contention telemetry |
| Misleading operational success | First-submission confirmation, live status and retained stop reasons | Dashboard-level generator liveness and durable run summaries |
| Audit/tenant hardening | Role/ownership checks and event history | SSO, tenant model, retention and database integrity controls |
| Data loss after failure | Persistent volumes and documented stop behavior | Tested backup/restore and recovery drills |

## 26. Conclusions and future direction

### What the project demonstrates

The project implements a coherent internal decision-support workflow around local AI: structured intake, asynchronous research, cited evidence, schema-constrained recommendations, explicit human decisions and narrowly authorized reuse. It also demonstrates the operational work needed to make such a workflow inspectable: authenticated APIs, revisions, idempotency, state persistence, reproducible containers, controlled inference, metrics, traces and recorded experiments.

Its central systems finding is that worker replication does not automatically scale a serialized model. The measured three-worker configuration provided no throughput advantage and failed the error target, while a one-worker configuration had a passing declared workload. The model-memory investigation and traffic-start incident further show that realistic variation and truthful status signals are essential. Both apparently stable repeated prompts and a successfully launched process can give an incomplete picture of actual operation.

### Completion statement

The revised synthetic demonstration scope was completed with the user-adjusted five-minute stability requirement, and later usability/automation fixes were added and verified. This report incorporates the source baseline through commit 12cb316 and the November 25 selected regression rerun. It does not restart services, rerun the real-model matrix or convert earlier snapshots into new performance evidence.

The system remains a constrained demonstration. Automatic precedent responses are not evidence of model learning through fine-tuning, not a substitute for an accountable insurer and not validated clinical decisions. The strongest defensible result is a reproducible, observable implementation with documented functional acceptance, a measured local bottleneck and explicit remaining risks.

### Proposed extension sequence

First, strengthen correctness at the policy boundary: make missing numerical conditions explicit, broaden labeled evidence/summary tests, and test altered/revoked policy text. Second, harden delivery and data integrity with an outbox, reconciliation, stronger relational constraints and tested recovery. Third, introduce enterprise identity/tenancy and data-governance controls before any sensitive-data deployment. Finally, repeat workload-controlled v2 performance tests, multi-hour diverse-input soaks and model-serving capacity comparisons with repeated trials. Each extension should earn its own evidence rather than inherit a completion percentage from the current demonstration.
