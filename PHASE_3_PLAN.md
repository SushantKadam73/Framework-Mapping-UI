# Phase 3 Plan: Human Review, Audit Log, Chatbot Q&A, and RAG with pgVector

## Phase goal

Complete the human-in-the-loop compliance workflow and add contextual RAG-powered knowledge.

Phase 3 should let a GRC lead review AI evidence assessments, approve or reject controls, record audit logs, propagate approved evidence through crosswalk mappings, and ask compliance questions through a chatbot backed by pgVector.

This phase turns the prototype into a unified compliance tracker with explainable AI assistance.

---

## Expected Phase 3 demo outcome

By the end of Phase 3, the demo should show:

1. A GRC lead opens pending AI reviews.
2. The lead sees evidence, AI comments, gaps, and risk score.
3. The lead approves or rejects the control.
4. The approval is recorded in an audit log.
5. Approved NIST SP 800-53 evidence propagates to mapped controls in other frameworks.
6. Dashboard compliance percentages update.
7. A chatbot answers questions using framework/control/evidence/RAG context.
8. RAG uses pgVector and can retrieve relevant policies, examples, framework text, and incident references.
9. The same app can run locally on Windows with OpenRouter and on Linux finals machine with models hosted on AMD MI300X.

---

## Final architecture

```text
Streamlit UI
  ├── Dashboard pages
  ├── Evidence upload pages
  ├── Human review pages
  └── Chatbot page

Application services
  ├── Framework/control service
  ├── Crosswalk mapping service
  ├── Evidence storage service
  ├── AI review service using Agno
  ├── Human review workflow service
  ├── Audit logging service
  └── RAG service

Storage
  ├── PostgreSQL
  ├── pgVector embeddings
  └── Evidence file store

Model providers
  ├── OpenRouter for Windows local development
  └── Local OpenAI-compatible endpoint for Linux MI300X finals
```

---

## Human-in-the-loop workflow

### Workflow states

Use clear control/review states.

```text
Not Started
In Progress
Evidence Uploaded
AI Reviewed
Pending Human Review
Approved
Rejected
Needs More Evidence
Satisfied by Crosswalk
Partially Satisfied by Crosswalk
```

### Review flow

```text
Evidence uploaded
  -> AI review generated
    -> Pending human review
      -> GRC lead approves
        -> Source control approved
        -> Audit log written
        -> Crosswalk status updated
        -> Dashboard recalculated

      -> GRC lead rejects
        -> Source control rejected
        -> Audit log written
        -> Evidence remains stored
        -> Remediation requested

      -> GRC lead requests more evidence
        -> Control status: Needs More Evidence
        -> Audit log written
        -> Control owner uploads additional evidence
```

---

## Human review UI

Create a Streamlit page called:

```text
Human Review Queue
```

### Review queue table

Columns:

- Review ID
- Framework
- Control code
- Control title
- Uploaded by
- Uploaded at
- AI recommendation
- Coverage score
- Risk score
- Status

Filters:

- Framework
- Control family
- AI recommendation
- Risk rating
- Status

### Review detail panel

Show:

- Control details.
- Uploaded evidence files.
- Evidence metadata and hashes.
- Extracted text preview.
- AI evidence summary.
- Requirement coverage table.
- Gaps and remediation suggestions.
- Risk score and rationale.
- Mapped controls impacted by approval.
- Reviewer comment box.

### Decision buttons

Buttons:

```text
Approve
Reject
Request More Evidence
```

Require reviewer comment for:

- Reject.
- Request More Evidence.

Recommended for approval too, but not mandatory for hackathon MVP.

---

## Approval and crosswalk propagation

### Source control approval

When the GRC lead approves a NIST SP 800-53 control:

1. Mark the source control as `Approved`.
2. Link the approved evidence upload to the control.
3. Store reviewer name, timestamp, and comment.
4. Write audit log event.
5. Evaluate crosswalk mappings.

### Target framework propagation

For each mapped target control:

| Mapping type | Target status after approval |
|---|---|
| `equivalent` | `Satisfied by Crosswalk` |
| `partial` | `Partially Satisfied by Crosswalk` |
| `related` | `Related Evidence Available` |
| `manual_review_required` | `Needs Mapping Review` |

Do not mark all mapped controls as directly `Approved`. This is important for compliance accuracy.

### Display language

Use careful wording:

```text
Satisfied by approved NIST SP 800-53 evidence via crosswalk mapping.
```

Avoid:

```text
Automatically compliant.
```

---

## Audit log

Audit logs are essential for the demo story.

### Events to log

- Evidence uploaded.
- Evidence extracted.
- AI review started.
- AI review completed.
- Human reviewer approved.
- Human reviewer rejected.
- Human reviewer requested more evidence.
- Crosswalk status updated.
- Chatbot question asked, if privacy allows.
- RAG document ingested.

### `audit_logs` table

| Field | Type | Notes |
|---|---|---|
| `id` | uuid/text | |
| `timestamp` | timestamp | |
| `actor` | text | `demo_user`, `grc_lead`, `system`, `ai_agent` |
| `action` | text | Example: `control_approved` |
| `entity_type` | text | `control`, `evidence`, `ai_review`, `crosswalk`, `rag_document` |
| `entity_id` | text | ID of affected object |
| `details` | jsonb/text | Structured details |
| `before_state` | jsonb/text | Optional |
| `after_state` | jsonb/text | Optional |

### Audit log UI

Create a page:

```text
Audit Trail
```

Features:

- Search by control code.
- Filter by actor/action/date.
- Show event timeline.
- Expand event details.
- Link to evidence upload/review.

---

## RAG goals

RAG should improve the agent and chatbot by retrieving contextual knowledge.

### Knowledge to ingest

Include data that helps review controls and answer GRC questions:

1. Framework control text:
   - NIST SP 800-53
   - NIST CSF 2
   - PCI-DSS v4
   - CIS Controls v8
   - NIST AI RMF
   - AIUC-1
2. Crosswalk mappings and rationales.
3. Control implementation examples.
4. Good policy examples.
5. Evidence examples.
6. Industry incidents and lessons learned.
7. AI governance references:
   - NIST AI RMF Playbook
   - AIUC-1 crosswalk data
   - OWASP Top 10 for LLM Applications
   - MITRE ATLAS
   - relevant public AI risk guidance

For hackathon purposes, curate a small high-quality RAG corpus instead of trying to ingest everything.

---

## RAG with PostgreSQL and pgVector

### Required extensions

PostgreSQL should have pgVector enabled.

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

### Tables

#### `rag_documents`

| Field | Type | Notes |
|---|---|---|
| `id` | uuid/text | |
| `title` | text | Document title |
| `source_type` | text | `framework`, `policy_example`, `incident`, `guidance`, `evidence_example` |
| `source_url` | text | Optional |
| `framework_id` | text | Optional |
| `control_id` | text | Optional |
| `created_at` | timestamp | |

#### `rag_chunks`

| Field | Type | Notes |
|---|---|---|
| `id` | uuid/text | |
| `document_id` | text | FK to `rag_documents.id` |
| `chunk_text` | text | Chunk content |
| `chunk_index` | int | |
| `metadata` | jsonb/text | Framework, control code, source, tags |
| `embedding` | vector | Dimension depends on embedding model |

Example metadata:

```json
{
  "framework_id": "nist_sp_800_53",
  "control_code": "AC-2",
  "source_type": "framework",
  "tags": ["access_control", "account_management"]
}
```

---

## Embedding model plan

### Local Windows development

Options:

1. Use a small local sentence-transformers embedding model on CPU.
2. Use OpenRouter only for chat and run embeddings locally.
3. Use a lightweight embedding API only if available for free.

Recommended local option:

```text
sentence-transformers/all-MiniLM-L6-v2
```

This is small and practical on Windows CPU.

### Finals on Linux MI300X

Use a local embedding model if possible, ideally served consistently with the rest of the stack.

Good embedding model options:

- `BAAI/bge-small-en-v1.5`
- `BAAI/bge-base-en-v1.5`
- `intfloat/e5-base-v2`
- `nomic-ai/nomic-embed-text-v1.5`

For a hackathon, embedding quality matters less than reliable retrieval.

### Important note

The pgVector column dimension must match the embedding model. If you switch embedding models between Windows and Linux, either:

1. Re-ingest the RAG corpus on Linux, or
2. Use the same embedding model in both environments.

Recommended: use the same embedding model in both environments.

---

## RAG ingestion pipeline

### Input folders

Recommended structure:

```text
rag_sources/
├── frameworks/
├── policy_examples/
├── evidence_examples/
├── incidents/
└── ai_governance/
```

### Ingestion steps

1. Read source document.
2. Extract text.
3. Split into chunks.
4. Add metadata.
5. Generate embeddings.
6. Store document and chunks in PostgreSQL/pgVector.

### Chunking strategy

For MVP:

```text
Chunk size: 700-1,000 tokens or 3,000-4,000 characters
Overlap: 100-200 tokens or 400-800 characters
```

Use metadata-aware chunking for framework controls:

- One control per chunk when possible.
- Include framework ID and control code in metadata.

---

## RAG retrieval strategy

### For evidence review

Retrieve context using:

- Selected control code.
- Control title.
- Control description.
- Evidence summary.
- Framework ID.

Return top 3-5 chunks.

Prioritize:

1. Exact same framework/control chunk.
2. Mapped controls.
3. Implementation guidance.
4. Evidence examples.
5. Similar incidents or risks.

### For chatbot

Use user question plus optional filters:

- Framework.
- Control.
- Evidence upload.
- Organization status.

Return top 5-8 chunks.

---

## Chatbot Q&A

Create a page:

```text
Compliance Assistant
```

### Chatbot capabilities

The chatbot should answer questions like:

- `What is our current NIST SP 800-53 compliance?`
- `Which controls are still high risk?`
- `Why was AC-2 not approved?`
- `What evidence is missing for access control?`
- `Which PCI-DSS controls are satisfied by approved NIST evidence?`
- `Show me AI governance controls related to model risk management.`
- `What policies should we upload for incident response?`

### Chatbot context sources

Use both structured database data and RAG.

Structured data:

- Control status.
- Evidence uploads.
- AI reviews.
- Human decisions.
- Crosswalk mappings.
- Audit logs.

RAG data:

- Framework guidance.
- Policy examples.
- Evidence examples.
- Incidents.
- AI governance references.

### Chatbot answer requirements

The chatbot should:

- Cite retrieved document titles or framework/control IDs.
- Avoid unsupported claims.
- Distinguish approved status from crosswalk-inferred status.
- Suggest next actions.
- Use concise answers suitable for dashboard users.

---

## Agno agents in Phase 3

Use separate agents or clearly separated tools/functions.

### Evidence Review Agent

Already introduced in Phase 2. In Phase 3, add RAG context.

Inputs:

- Control.
- Evidence.
- Crosswalk mapping.
- Retrieved RAG chunks.

Output:

- Structured AI review JSON.

### Compliance Q&A Agent

Purpose:

- Answer user questions using database state and RAG.

Tools it can use:

- `get_control_status`
- `get_framework_summary`
- `get_crosswalk_mappings`
- `get_evidence_reviews`
- `retrieve_rag_context`

### Crosswalk Reasoning Agent, optional

Only add if time allows.

Purpose:

- Suggest potential mappings for AI frameworks.
- Mark them as `AI-assisted, requires validation`.

Do not let AI-generated mappings become authoritative without human review.

---

## AI framework research and RAG content

Since AI framework mapping is less definitive, handle it carefully.

### NIST AI RMF structure

Represent NIST AI RMF around its core functions:

- Govern
- Map
- Measure
- Manage

For each function, include categories/subcategories or outcomes from official NIST resources.

### AIUC-1

Use AIUC-1 crosswalk resources as the preferred source for AI cross-framework mapping.

Source:

```text
https://www.aiuc-1.com/crosswalks
```

### AI governance RAG sources

Recommended sources to add:

- NIST AI RMF 1.0.
- NIST AI RMF Playbook.
- NIST Generative AI Profile if relevant.
- AIUC-1 crosswalk documents.
- OWASP Top 10 for LLM Applications.
- MITRE ATLAS.
- Public incident examples involving model misuse, privacy leakage, prompt injection, data poisoning, or insecure model deployment.

### AI mapping rule

Use three labels:

```text
Verified official mapping
Manual GRC mapping
AI-assisted candidate mapping
```

Only `Verified official mapping` and reviewed `Manual GRC mapping` should affect dashboard compliance.

---

## Finals deployment plan for Linux MI300X

### Target runtime

```text
Linux
ROCm installed
vLLM with ROCm support
OpenAI-compatible API server
PostgreSQL with pgVector
Streamlit app
```

### Model serving plan

Serve a chat model:

```text
vLLM OpenAI-compatible server on port 8000
```

App config:

```env
APP_ENV=finals
MODEL_PROVIDER=local
LOCAL_MODEL_BASE_URL=http://localhost:8000/v1
LOCAL_MODEL_NAME=<model-name-served-by-vllm>
DATABASE_URL=postgresql://<user>:<password>@localhost:5432/grc_dashboard
EVIDENCE_ROOT=/opt/grc-dashboard/evidence_store
```

### Embedding model plan

Use the same embedding model as local dev if possible.

If embeddings are generated locally in Python using sentence-transformers, this can run on CPU if corpus is small. For finals, pre-ingesting the corpus before the demo is recommended.

### Deployment checklist

- [ ] Install Python version compatible with app.
- [ ] Install PostgreSQL.
- [ ] Enable pgVector.
- [ ] Create database and tables.
- [ ] Install ROCm and verify MI300X access.
- [ ] Start vLLM OpenAI-compatible model server.
- [ ] Configure `.env` for local model provider.
- [ ] Run RAG ingestion.
- [ ] Start Streamlit.
- [ ] Run full demo flow before judging.

---

## Streamlit pages for Phase 3

Final page set:

1. Executive Dashboard
2. Framework Library
3. Crosswalk Dashboard
4. Evidence Submission
5. AI Review Results
6. Human Review Queue
7. Audit Trail
8. Compliance Assistant
9. RAG Admin, optional

### RAG Admin page, optional

Useful for demo transparency.

Features:

- Upload RAG source document.
- Ingest document.
- Show chunk count.
- Search test query.
- Display retrieved chunks.

---

## End-to-end demo script

1. Open Executive Dashboard and show current compliance posture.
2. Open Framework Library and select NIST SP 800-53.
3. Select a control, for example `AC-2 Account Management`.
4. Show crosswalk mappings to NIST CSF 2, PCI-DSS v4, and CIS Controls v8.
5. Upload evidence for the NIST control.
6. Run AI review.
7. Show AI gaps, risk score, and recommendation.
8. Open Human Review Queue.
9. Approve the evidence as GRC lead.
10. Show audit log entry for approval.
11. Return to Crosswalk Dashboard and show mapped controls now updated as satisfied or partially satisfied by crosswalk.
12. Return to Executive Dashboard and show improved compliance percentages.
13. Ask chatbot:
    - `Which controls are high risk?`
    - `What evidence is missing for AC-2?`
    - `Which PCI-DSS controls are satisfied by this NIST evidence?`
14. Explain finals setup:
    - local OpenRouter during development,
    - local MI300X-hosted models for final demo,
    - same provider interface.

---

## Phase 3 implementation steps

### Step 1: Add PostgreSQL and pgVector schema

Create tables for:

- Frameworks.
- Controls.
- Crosswalk mappings.
- Evidence uploads.
- Evidence files.
- AI reviews.
- Human reviews.
- Audit logs.
- RAG documents.
- RAG chunks.

### Step 2: Add human review table

Suggested `human_reviews` table:

| Field | Type | Notes |
|---|---|---|
| `id` | uuid/text | |
| `ai_review_id` | text | FK |
| `control_id` | text | FK |
| `reviewer` | text | |
| `decision` | text | `approved`, `rejected`, `needs_more_evidence` |
| `comment` | text | |
| `reviewed_at` | timestamp | |

### Step 3: Build human review queue

Add UI for pending reviews and decision actions.

### Step 4: Implement audit logger

Create one function:

```python
log_event(actor, action, entity_type, entity_id, details, before_state=None, after_state=None)
```

Call it consistently across upload, review, approval, rejection, crosswalk updates, and RAG ingestion.

### Step 5: Implement crosswalk propagation after approval

When a source control is approved:

1. Find mappings.
2. Update target statuses based on mapping type.
3. Link target status to the source evidence/review.
4. Write audit log entries.

### Step 6: Implement RAG ingestion

Create:

```python
ingest_document(path, source_type, metadata)
chunk_text(text)
embed_chunks(chunks)
store_chunks(chunks, embeddings)
```

### Step 7: Implement RAG retrieval

Create:

```python
retrieve_context(query, filters=None, top_k=5)
```

Support filters:

- framework ID
- control code
- source type

### Step 8: Add RAG to evidence review

Update the evidence review prompt to include retrieved chunks.

### Step 9: Add chatbot

Build chat UI using `st.chat_message` and `st.chat_input`.

For each question:

1. Retrieve structured dashboard data if needed.
2. Retrieve RAG context.
3. Ask model to answer with citations.
4. Display answer and sources.

### Step 10: Prepare Linux finals deployment

Create:

- `.env.example`
- `requirements.txt`
- `README.md` run instructions
- optional `scripts/run_local.sh`
- optional `scripts/ingest_rag.py`

---

## Phase 3 acceptance criteria

Phase 3 is complete when:

- [ ] GRC lead can see pending AI reviews.
- [ ] GRC lead can approve, reject, or request more evidence.
- [ ] Human decision is saved.
- [ ] Audit log records upload, AI review, human decision, and crosswalk propagation.
- [ ] Approved NIST controls update mapped framework controls according to mapping type.
- [ ] Dashboard compliance metrics update after approval.
- [ ] pgVector is enabled and stores RAG chunks.
- [ ] RAG retrieval returns relevant framework/guidance chunks.
- [ ] Evidence review agent uses RAG context.
- [ ] Chatbot answers compliance questions using database state and RAG.
- [ ] App supports OpenRouter local development and local MI300X model endpoint through config.
- [ ] Finals deployment steps are documented.

---

## Suggested one-day time budget for Phase 3

| Time | Task |
|---:|---|
| 45 min | Human review table and state transitions |
| 60 min | Human Review Queue UI |
| 45 min | Audit logger and Audit Trail page |
| 60 min | Crosswalk propagation after approval |
| 75 min | pgVector schema and RAG ingestion |
| 60 min | RAG retrieval and evidence review context |
| 60 min | Chatbot Q&A page |
| 45 min | Linux/MI300X config and demo testing |

---

## Minimum viable Phase 3 if time is short

If you are running out of time, implement only:

1. Human Review Queue.
2. Approve/reject decisions.
3. Audit log.
4. Crosswalk propagation after approval.
5. Basic RAG retrieval over framework documents.
6. Simple chatbot answering from RAG.

Skip:

- Advanced RAG admin page.
- AI-assisted mapping agent.
- OCR.
- Complex role-based access control.
- Full multi-organization support.

---

## Important demo messaging

Use this positioning:

```text
This system does not replace the GRC lead. It reduces manual evidence review effort by preparing a structured, traceable, AI-assisted assessment. Final approval remains human-controlled, and cross-framework compliance is propagated only through reviewed mappings.
```

This is strong for judges because it balances automation with governance.

---

## Final implementation priority

1. Human approval workflow.
2. Audit trail.
3. Crosswalk propagation.
4. Dashboard update after approval.
5. pgVector RAG ingestion.
6. Chatbot Q&A.
7. MI300X local model switch.
8. Demo polish.

The winning demo story is the end-to-end flow: upload evidence, AI reviews it, human approves it, audit log records it, crosswalk dashboards update, and chatbot explains the current compliance posture.
