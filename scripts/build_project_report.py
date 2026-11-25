"""Assemble and render the current extensive project report; no services started."""
import json
import re
from pathlib import Path
from reportlab.graphics.shapes import Drawing
import build_technical_pdf as pdf

ROOT=Path(__file__).resolve().parents[1]


def data_model():
    d=Drawing(pdf.CW,245)
    for x,y,title,sub in [(0,175,'Users / sessions','Identity and session tokens'),(175,175,'Cases','Current revision + linked run'),(350,175,'Runs','Input, result and timings'),(0,75,'Run ownership','User/hospital authorization'),(175,75,'Case events','History and previous run IDs'),(350,75,'Steps / costs','Trace and token usage'),(175,0,'Precedents','Human-authorized reusable result')]:
        pdf.box(d,x,y,145,48,title,sub)
    pdf.arrow(d,145,199,175,199);pdf.arrow(d,320,199,350,199)
    pdf.arrow(d,72,175,72,123);pdf.arrow(d,247,175,247,123);pdf.arrow(d,422,175,422,123)
    pdf.arrow(d,247,75,247,48)
    return [d,pdf.para('Figure 7. Logical data relationships. Identifier links shown here are not a claim that every relationship has a declared database foreign key.','Caption')]


def compose():
    context=(ROOT/'docs/report/PROJECT_CONTEXT.md').read_text(encoding='utf-8')
    cases=(ROOT/'docs/report/PROJECT_CASE_STUDIES.md').read_text(encoding='utf-8')
    original=(ROOT/'docs/TECHNICAL_DOCUMENT.md').read_text(encoding='utf-8')
    main=original.split('## 1. Executive technical summary',1)[1]
    main='## 1. Executive technical summary'+main
    body,reference=main.split('## 20. Reproduction commands and repository reference register',1)
    reference,appendices=reference.split('## Appendix A. Interface examples and state interpretation',1)
    body=body.replace('Chapter 20','Appendix C')
    body=re.sub(r'Chapter (\d+)',lambda m:'Chapter '+str(int(m.group(1))+3),body)
    body=re.sub(r'^## (\d+)\.',lambda m:'## '+str(int(m.group(1))+3)+'.',body,flags=re.M)
    body=body.replace('## 4. Executive technical summary','## 4. Implemented system overview and evidence boundaries',1)
    body=body.replace('the repository reference register in Chapter 20','the repository reference register in Appendix C')
    body=body.replace('Seventy-six targeted regression checks passed before the subsequent frontend convenience additions, which received their own deployed browser acceptance checks.','The selected regression suite grew from 76 to 90 checks through later extensions; the 90-check suite was rerun successfully on November 25. Deployed browser/model acceptance and historical measurements retain their original dates.')
    body=body.replace('Seventy-six targeted regression checks passed for the base handover. The reviewer-summary/v2 extension subsequently passed 77 regression checks and real-model/browser acceptance; frontend convenience additions also received deployed browser checks.','The base handover recorded 76 checks; the v2 summary recorded 77, and later traffic/preflight extensions brought the selected suite to 90. Those 90 checks passed again on November 25 without starting project services.')
    body=body.replace('All dates in this document use the project date, 17 November 2026, unless explicitly historical.', 'This report was compiled on 25 November 2026; November 17 and November 20 experiment dates are retained explicitly rather than treated as new measurements.')
    body=body.replace('### Logical data model','[[datamodel]]\n\n### Logical data model',1)
    body=body.replace('### Research and verification graph','The classify, research and verifier roles are implemented mainly as explicit Python logic and tool calls. LangGraph orchestrates their bounded state transitions; the separate Ollama assessment supplies the generated summary/recommendation. Multiple named roles do not mean the system is running multiple independent LLMs or unrestricted clinical agents.\n\n### Research and verification graph',1)
    needle='### Clock and attribution correction'
    additions='''### Committed decision telemetry and dashboard meaning

The current application additionally exposes preauth_case_decisions_total labeled by outcome and source. Reviewer/override counters increment after successful commits; automatic outcomes increment after the worker commits the terminal result and precedent decision. Metrics are best-effort process telemetry and are not an exactly-once durable audit ledger. A crash between commit and increment is not reconciled from the database.

The Grafana workflow panels show decisions per minute using a two-minute rate and decision totals since service start. The source human includes the explicitly simulated reviewer in the traffic generator; precedent denotes guarded automatic reuse. Zero-valued bounded label combinations are initialized for predictable scraping. Counters reset on process restart and include manual activity. Generator-specific counts/status come from its own live snapshots, not from assuming that Grafana is open. [R22, E10, E11]

Prometheus pulls time-stamped labeled numerical series, while Grafana presents query results and Jaeger shows per-request traces. These signals answer different questions: how the service behaves overall, where one request spent processing time, and who made the business decision. The five-second desk scrape interval is configured locally; Prometheus itself does not validate policy correctness. [T4]

'''
    body=body.replace(needle,additions+needle,1)
    reference=reference.replace('shown in Chapter 18','shown in Chapter 21')
    reference=reference.replace('| R21 | docs/INTERNAL_TOOL_DEMO.md; RUNBOOK.md | Reproduction and operator procedures |','| R21 | demo.md; docs/INTERNAL_TOOL_DEMO.md; RUNBOOK.md | Manual-first presentation and operation |\n| R22 | scripts/traffic_demo.py; start_traffic_demo.ps1; stop_traffic_demo.ps1; status_traffic_demo.ps1 | Isolated paced demo, lifecycle and visibility |\n| R23 | src/preauth/obs/metrics.py; ops/grafana/dashboards/preauth-overview.json | Committed-decision counters and provisioned panels |')
    reference=reference.replace('The source snapshot follows commit 997f31f, including the reviewer-summary/v2 extension, on top of dacc1f9 for sample-claim autofill.','This report inspects commit 12cb316, including later demo/visibility changes, and retains original experiment dates. It does not claim the November 17 experiments ran on this later revision.')
    reference+='''

### Additional project-report evidence

| ID | Repository path | Evidence boundary |
| E10 | docs/evidence/automated-demo-cycle.json; automated-demo-controls.json; automated-demo-dashboard.png | Complete ten-case v2 workflow cycle, controls and visual telemetry |
| E11 | docs/evidence/traffic-startup-visibility.json; powershell51-startup.json | Zero-claim RAM stop, corrected status/preflight and shell compatibility |
| E12 | docs/evidence/project-report-regression-2026-11-25.json | Current 90-check selected regression rerun, using local fixtures |

### Primary technical references

These sources explain technical foundations. They do not independently validate this application's results. Accessed 25 November 2026.

| ID | Source | Link |
| T1 | Lewis et al. (2020), Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks | https://arxiv.org/abs/2005.11401 |
| T2 | Reimers and Gurevych (2019), Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks | https://arxiv.org/abs/1908.10084 |
| T3 | Sentence Transformers, all-MiniLM-L6-v2 model card | https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2 |
| T4 | Prometheus official documentation, Overview | https://prometheus.io/docs/introduction/overview/ |
'''
    appendices='## Appendix A. Interface examples and state interpretation'+appendices
    package_rows=[]
    for line in (ROOT/'requirements.txt').read_text().splitlines():
        if line.strip() and not line.startswith('#') and '==' in line:
            name,version=line.strip().split('==',1)
            package_rows.append(f'| {name} | {version} |')
    dependencies='''
## Appendix D. Pinned software and model configuration

These values come from requirements.txt and the Compose/profile artifacts, not a recommendation to install the newest upstream release. Browser acceptance additionally uses Playwright with installed Microsoft Edge; that tooling is not listed as a core runtime requirement.

| Python package | Pinned version |
|---|---|
'''+ '\n'.join(package_rows)+'''

| Container / model component | Selected version / profile |
|---|---|
| PostgreSQL | postgres:16-alpine |
| Redis | redis:7-alpine |
| Prometheus | prom/prometheus:v2.55.0 |
| Grafana | grafana/grafana:11.2.2 |
| Jaeger | jaegertracing/all-in-one:1.60 |
| Redis exporter | oliver006/redis_exporter:v1.66.0 |
| Model | qwen3:4b; Q4_K_M; recorded digest in Chapter 24 |
| Model limits | Context 4096; output 512; no thinking; one inference slot |
| Core worker profile | Concurrency one; job timeout 90 seconds |
| API / worker memory limits | 512 MiB / 2 GiB in the desk override |
| Local defaults | Queue capacity 64; automation off in base Settings, on in the desk profile |

Optional cAdvisor and the original stub provider are not part of the active eight-service desk monitoring profile. The host Docker/Ollama installation versions should be inventoried again after upgrades; image/model identifiers and configuration are more specific than a product name alone.

## Appendix E. Control algorithms and operating links

### Precedent authorization procedure

```text
On a reviewer decision:
  verify role, ownership, current revision and awaiting-review state
  if reuse was requested:
    require eligible current evidence and matching recommendation/outcome
    create a human precedent with exact facts, policy version and reason
  commit human decision and audit event

On a newly assessed case:
  require current eligibility and valid calibration/model metadata
  select active precedents for the same policy version
  compute semantic scores using normalized clinical descriptions
  retain only exact-material-fact matches above the similarity threshold
  if matching outcomes conflict or disagree with current assessment:
    leave for review
  otherwise record a precedent outcome and causal ID
  commit the final case decision with the terminal run result
```

### Bounded admission and resource protection

```text
At API queue admission:
  acquire shared admission lock with bounded wait/lease
  read queued + running ARQ job count
  reject machine admission at configured capacity
  otherwise enqueue the run, then release the lock

At demo startup:
  check free RAM against max(2 GiB, 15 percent physical RAM)
  refuse unsuitable startup before creating a run
  confirm first real submission before reporting active traffic

While demo traffic is active:
  operate only on run-owned cases, one assessment at a time
  pause new submissions below reserve
  stop after 30 seconds below reserve or excessive existing queue pressure
  preserve events, progress and stop cause
  on supported stop, drain and revoke run-owned temporary precedents
```

The pseudocode summarizes the source; it does not specify exactly-once cross-database/Redis delivery or survival under arbitrary process termination. Admission-lock and inference-lock leases, inner deadlines and the outer job timeout require coordinated design as the system expands.

### Local interfaces

| Interface | URL |
|---|---|
| Application | http://localhost:8000/ |
| API docs / schema | http://localhost:8000/docs and http://localhost:8000/openapi.json |
| Readiness / liveness | http://localhost:8000/readyz and http://localhost:8000/healthz |
| API metrics | http://localhost:8000/metrics |
| Grafana dashboard | http://localhost:3000/d/preauth-overview |
| Prometheus queries / targets | http://localhost:9090/graph and http://localhost:9090/targets |
| Jaeger traces | http://localhost:16686/ |

For the exact manual-start and faculty presentation sequence, use root demo.md. It separates one personal review from independently triggered load traffic with presenter-chosen duration and interval. For detailed traffic/status/stop behavior use docs/AUTOMATED_DEMO.md. Local URLs work only while the associated services are running. Report generation itself does not start them.
'''
    text='# Health Insurance Pre-Authorisation Desk: Technical Project Report\n\nFaculty review edition | 25 November 2026\n\n'+context+'\n'+body+'\n'+cases+'\n'+appendices+'\n## Appendix C. Reproduction and reference register\n'+reference+'\n'+dependencies
    destination=ROOT/'docs/PROJECT_REPORT.md'
    destination.write_text(text,encoding='utf-8')
    return destination


def build():
    pdf.SOURCE=compose()
    pdf.OUT=ROOT/'output/pdf/Policy_Desk_Project_Report.pdf'
    pdf.DOCUMENT_TITLE='Health Insurance Pre-Authorisation Desk - Technical Project Report'
    pdf.COVER_SUBTITLE='Technical Project Report<br/>Design, implementation and evaluation'
    pdf.EDITION_DATE='25 November 2026'
    pdf.HEADER_TEXT='POLICY DESK / PROJECT REPORT'
    pdf.START_NEW_CHAPTERS={1,6,13,19,23,26}
    pdf.COVER_DESCRIPTION='Faculty review edition. A source-grounded account of objectives, requirements, architecture, implementation, experiments, engineering incidents and future work. Source baseline: 12cb316.'
    pdf.EXTRA_FIGURES.update({'datamodel':data_model,'demodashboard':lambda:pdf.figure('docs/evidence/automated-demo-dashboard.png','Figure 8. Recorded live workflow telemetry: reviewer-account decisions versus precedent reuse. Screenshot from the retained demonstration, not a newly executed load test.')})
    pdf.build()


if __name__=='__main__':build()
