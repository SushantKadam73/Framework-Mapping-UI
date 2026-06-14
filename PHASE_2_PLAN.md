# Phase 2 Plan: Evidence Mapping, AI Agent Review, Gap Analysis, and Risk Scoring

## Phase goal

Build the evidence review workflow.

Phase 2 should let a user upload evidence for a control, have an AI agent perform a structured review, and produce a reviewer-ready assessment containing:

1. Preliminary evidence checks.
2. Control requirement coverage analysis.
3. Gaps and missing artifacts.
4. Risk scoring.
5. AI-generated comments for the GRC lead.
6. Recommended decision: approve, reject, or request more evidence.

The GRC lead will not approve/reject until Phase 3. In Phase 2, the system prepares the review package.

---

## Hackathon constraints

### Local development

- Windows machine.
- Streamlit UI.
- OpenRouter free models for local AI calls.
- Agno for agent orchestration.
- Evidence stored in a centralized local folder.
- PostgreSQL preferred, but JSON/SQLite fallback acceptable if setup time is tight.

### Finals deployment

- Linux machine with AMD MI300X.
- Models should be hosted locally on the GPU.
- AI provider should switch from OpenRouter to local model serving using config only.
- Evidence paths must be cross-platform.

Use `pathlib.Path` everywhere for file handling.

---

## Expected Phase 2 demo outcome

By the end of Phase 2, the demo should show:

1. User selects a framework and control.
2. User uploads evidence files.
3. Evidence is stored in a traceable folder structure.
4. AI agent reviews the evidence against the selected control.
5. App displays:
   - preliminary check result,
   - evidence summary,
   - control coverage score,
   - gaps,
   - risks,
   - recommended decision,
   - reviewer notes.
6. Review result is saved and visible later.

---

## Evidence storage design

Store evidence in a centralized folder with deterministic naming.

Recommended structure:

```text
evidence_store/
└── demo_org/
    └── nist_sp_800_53/
        └── AC-2/
            └── 2026-06-14_143000_upload_001/
                ├── metadata.json
                ├── original/
                │   ├── access_control_policy.pdf
                │   └── user_access_review.xlsx
                ├── extracted/
                │   ├── access_control_policy.txt
                │   └── user_access_review.txt
                └── review/
                    └── ai_review.json
```

Use safe folder names:

```text
organization_id/framework_id/control_code/timestamp_upload_id/
```

Avoid spaces and special characters in generated paths.

---

## Evidence metadata

Each upload should create `metadata.json`.

Example:

```json
{
  "upload_id": "2026-06-14_143000_upload_001",
  "organization_id": "demo_org",
  "framework_id": "nist_sp_800_53",
  "control_code": "AC-2",
  "uploaded_by": "demo_user",
  "uploaded_at": "2026-06-14T14:30:00Z",
  "files": [
    {
      "original_filename": "access_control_policy.pdf",
      "stored_filename": "access_control_policy.pdf",
      "content_type": "application/pdf",
      "sha256": "...",
      "size_bytes": 123456
    }
  ],
  "status": "submitted_for_ai_review"
}
```

Hashing files with SHA-256 is useful for audit traceability and deduplication.

---

## Supported evidence types for hackathon MVP

Prioritize text-based evidence first.

### Recommended Phase 2 support

- `.txt`
- `.md`
- `.csv`
- `.json`
- `.pdf`
- `.docx`

### Optional if time allows

- `.xlsx`
- `.png` / `.jpg` screenshots with OCR

For a one-day hackathon, avoid OCR unless it is central to your demo.

---

## Evidence extraction

Create a simple extraction layer.

Recommended functions:

```python
extract_text_from_file(path: Path) -> str
extract_text_from_pdf(path: Path) -> str
extract_text_from_docx(path: Path) -> str
extract_text_from_csv(path: Path) -> str
extract_text_from_json(path: Path) -> str
```

Suggested Python packages:

```text
pypdf
python-docx
pandas
openpyxl
```

Keep extracted text files under:

```text
evidence_store/.../extracted/
```

This lets the AI agent review consistent text input instead of repeatedly parsing files.

---

## Database additions for Phase 2

Add evidence and AI review tables if using PostgreSQL.

### `evidence_uploads`

| Field | Type | Notes |
|---|---|---|
| `id` | uuid/text | Upload ID |
| `organization_id` | text | Default `demo_org` |
| `framework_id` | text | Example `nist_sp_800_53` |
| `control_id` | text | Selected control |
| `control_code` | text | Denormalized for easy display |
| `storage_path` | text | Path to upload folder |
| `uploaded_by` | text | Demo user or reviewer |
| `uploaded_at` | timestamp | |
| `status` | text | `uploaded`, `extracted`, `ai_reviewed`, `failed` |

### `evidence_files`

| Field | Type | Notes |
|---|---|---|
| `id` | uuid/text | |
| `upload_id` | text | FK to `evidence_uploads.id` |
| `original_filename` | text | |
| `stored_path` | text | |
| `extracted_text_path` | text | |
| `sha256` | text | |
| `size_bytes` | int | |
| `content_type` | text | |

### `ai_reviews`

| Field | Type | Notes |
|---|---|---|
| `id` | uuid/text | |
| `upload_id` | text | FK to evidence upload |
| `control_id` | text | |
| `model_provider` | text | `openrouter` or `local` |
| `model_name` | text | |
| `preliminary_result` | text | `pass`, `fail`, `warning` |
| `coverage_score` | numeric | 0-100 |
| `risk_score` | numeric | 0-100 |
| `recommended_decision` | text | `approve`, `reject`, `needs_more_evidence` |
| `review_json` | jsonb/text | Full structured output |
| `created_at` | timestamp | |

---

## AI agent architecture with Agno

Use Agno to create a focused compliance evidence reviewer agent.

### Agent responsibilities

The AI agent should:

1. Read the selected control text.
2. Read uploaded evidence text.
3. Run preliminary checks.
4. Compare evidence against control requirements.
5. Identify gaps.
6. Assign a risk score.
7. Produce a structured JSON review.
8. Avoid making a final compliance decision without human review.

### Important boundary

The agent should recommend, not approve.

Use language like:

```text
Recommended decision: Approve pending GRC lead validation
```

Do not say:

```text
Control is officially compliant
```

---

## Provider abstraction for AI calls

Create a model provider abstraction before integrating Agno deeply.

### Config

```env
MODEL_PROVIDER=openrouter
OPENROUTER_API_KEY=
OPENROUTER_MODEL=meta-llama/llama-3.1-8b-instruct:free
LOCAL_MODEL_BASE_URL=http://localhost:8000/v1
LOCAL_MODEL_NAME=local-mi300x-model
```

### Runtime behavior

```text
Windows local development:
Streamlit -> Agno -> OpenRouter model

Linux finals:
Streamlit -> Agno -> local OpenAI-compatible endpoint -> MI300X-hosted model
```

### Recommended final inference stack

For AMD MI300X, plan for:

```text
ROCm + vLLM OpenAI-compatible server
```

The app should call the local model like an OpenAI-compatible API:

```text
http://localhost:8000/v1/chat/completions
```

This makes finals deployment much easier because your application code does not need to know GPU-specific details.

---

## AI review workflow

### Step 1: User selects control

Input:

- Framework: default `NIST SP 800-53`
- Control: example `AC-2 Account Management`

The UI should show:

- Control title
- Control description
- Related mapped controls
- Required evidence examples if available

### Step 2: User uploads evidence

UI components:

- `st.file_uploader(..., accept_multiple_files=True)`
- Evidence type selector:
  - Policy
  - Procedure
  - Screenshot
  - Export/report
  - Ticket/change record
  - Audit artifact
  - Other
- Optional evidence description text area

### Step 3: Store and extract evidence

Backend:

1. Create upload folder.
2. Save original files.
3. Compute SHA-256 hashes.
4. Extract text.
5. Save extracted text.
6. Create metadata.

### Step 4: Preliminary check

The preliminary check should be deterministic where possible.

Checks:

- File exists and is readable.
- File is not empty.
- Extracted text is not empty.
- Evidence appears relevant to the selected control.
- Evidence date is present or inferable if possible.
- Evidence owner/source is present if possible.
- Evidence is not only a generic policy when the control needs operational proof.

Output:

```json
{
  "preliminary_check": {
    "status": "pass",
    "issues": [],
    "warnings": ["Evidence date was not clearly found."]
  }
}
```

### Step 5: Detailed control requirement review

Break the control into review criteria.

For example, for an access control/account management control:

- Are account creation procedures defined?
- Are account modification procedures defined?
- Are account disabling/removal procedures defined?
- Is periodic access review documented?
- Are privileged accounts addressed?
- Is ownership/responsibility clear?
- Is there evidence of actual implementation?

The agent should compare evidence against each criterion.

### Step 6: Gap analysis

The agent should produce:

- Missing requirements.
- Weak evidence.
- Ambiguous evidence.
- Suggested remediation.
- Evidence that should be requested next.

### Step 7: Risk scoring

Keep risk scoring simple and explainable.

Recommended score:

```text
Risk score = impact_weight + gap_weight + evidence_quality_weight
```

Use 0-100 where:

- `0-20`: Low risk
- `21-50`: Medium risk
- `51-80`: High risk
- `81-100`: Critical risk

Suggested scoring inputs:

| Factor | Max points | Description |
|---|---:|---|
| Control criticality | 30 | How important the control is |
| Evidence gap severity | 40 | Missing or weak evidence |
| Evidence freshness | 15 | Old or undated evidence |
| Implementation proof | 15 | Policy-only vs operational proof |

Example:

```json
{
  "risk_score": 62,
  "risk_rating": "High",
  "risk_rationale": "Evidence includes a policy but lacks operational proof of periodic access reviews."
}
```

### Step 8: Recommended decision

Use three decisions:

```text
approve
needs_more_evidence
reject
```

Suggested decision logic:

| Condition | Recommendation |
|---|---|
| Coverage >= 85 and risk <= 30 | `approve` |
| Coverage 50-84 or risk 31-70 | `needs_more_evidence` |
| Coverage < 50 or risk > 70 | `reject` |

The AI can recommend, but the lead decides in Phase 3.

---

## Structured AI output

Force the AI agent to return JSON. This is important for Streamlit display and auditability.

Recommended schema:

```json
{
  "control": {
    "framework_id": "nist_sp_800_53",
    "control_code": "AC-2",
    "title": "Account Management"
  },
  "evidence_summary": "The uploaded evidence includes an access control policy and a user access review export.",
  "preliminary_check": {
    "status": "pass",
    "issues": [],
    "warnings": ["Evidence date is present for the export but not for the policy."]
  },
  "requirement_coverage": [
    {
      "requirement": "Account creation and approval process is documented.",
      "status": "covered",
      "evidence_reference": "access_control_policy.pdf, section 3.1",
      "comments": "The policy describes manager approval before account creation."
    },
    {
      "requirement": "Periodic access reviews are performed.",
      "status": "partially_covered",
      "evidence_reference": "user_access_review.xlsx",
      "comments": "The export shows review data, but approval evidence is incomplete."
    }
  ],
  "coverage_score": 76,
  "gaps": [
    {
      "gap": "No evidence of privileged account review approval.",
      "severity": "medium",
      "recommended_fix": "Upload privileged account review sign-off or ticket evidence."
    }
  ],
  "risk_score": 48,
  "risk_rating": "Medium",
  "risk_rationale": "Core process is documented, but operational proof is incomplete.",
  "recommended_decision": "needs_more_evidence",
  "reviewer_comments": "Ask the control owner for privileged access review approval evidence before approving."
}
```

---

## Prompt design

### System prompt

```text
You are a GRC evidence review assistant. Your job is to help a human GRC lead evaluate whether uploaded evidence satisfies a selected compliance control. You do not make final compliance decisions. You provide structured analysis, gaps, risk scoring, and a recommended decision for human review.
```

### User prompt template

```text
Review the following evidence against the selected control.

Framework: {framework_name}
Control code: {control_code}
Control title: {control_title}
Control description: {control_description}
Mapped controls: {mapped_controls}

Evidence metadata:
{evidence_metadata}

Extracted evidence text:
{evidence_text}

Return only valid JSON using the required schema.
```

### Guardrails

Tell the model:

- Do not invent evidence.
- Quote or reference exact evidence sections when possible.
- If evidence is missing, say it is missing.
- If unsure, mark status as `unknown` or `needs_more_evidence`.
- Do not claim official compliance.

---

## RAG preparation in Phase 2

Full RAG is Phase 3, but Phase 2 should prepare for it.

Add optional context fields to the AI prompt:

```text
Relevant framework guidance:
{rag_context_placeholder}

Known good evidence examples:
{example_context_placeholder}
```

For Phase 2, this can be empty or loaded from static local markdown files.

This keeps the review prompt ready for pgVector retrieval later.

---

## Streamlit pages for Phase 2

### Page 1: Evidence submission

Components:

- Framework selector.
- Control selector.
- Control details panel.
- File uploader.
- Evidence type selector.
- Submit button.

After submit:

- Show stored upload ID.
- Show extracted text preview.
- Show run AI review button.

### Page 2: AI review results

Components:

- Upload/review selector.
- Evidence summary.
- Preliminary check status.
- Coverage score metric.
- Risk score metric.
- Recommended decision badge.
- Requirement coverage table.
- Gaps table.
- Reviewer comments.

### Page 3: Evidence history

Components:

- Filter by framework/control/status.
- Table of uploads.
- Link to stored evidence path.
- Review status.

---

## Crosswalk behavior in Phase 2

When evidence is reviewed for a NIST SP 800-53 control:

1. AI review is attached to the NIST source control.
2. Mapped controls should show `Evidence available via crosswalk`.
3. Do not mark target framework controls as approved yet.
4. Show projected impact:
   - Equivalent mapping: likely satisfies target control.
   - Partial mapping: may partially satisfy target control.
   - Related mapping: relevant supporting evidence only.

This is important for trust. Crosswalk propagation should happen only after human approval in Phase 3.

---

## Local development with OpenRouter

Use OpenRouter only through environment configuration.

Example `.env`:

```env
MODEL_PROVIDER=openrouter
OPENROUTER_API_KEY=your_key_here
OPENROUTER_MODEL=meta-llama/llama-3.1-8b-instruct:free
```

Do not hardcode the API key.

Keep prompts short enough for free models. For long evidence files:

1. Extract text.
2. Truncate for MVP if needed.
3. Prefer chunk summarization if time allows.

Simple MVP strategy:

```text
If evidence text is too long, keep:
- first 4,000 characters,
- last 2,000 characters,
- file metadata,
- extracted headings if available.
```

Better strategy if time allows:

- Split evidence into chunks.
- Summarize each chunk.
- Review using combined summaries.

---

## Finals deployment with MI300X

### Target architecture

```text
Streamlit app
  -> Agno agent
    -> OpenAI-compatible local inference endpoint
      -> vLLM on ROCm
        -> model hosted on AMD MI300X
```

### Suggested local model qualities

For evidence review, choose an instruction model that is strong at:

- long-context reasoning,
- structured JSON output,
- policy/compliance text analysis,
- summarization.

Possible model families to evaluate depending on availability and memory:

- Llama 3.1/3.3 Instruct variants.
- Qwen2.5/Qwen3 Instruct variants.
- Mixtral/Mistral instruct variants.
- DeepSeek distill instruct variants if compatible with your serving stack.

For the hackathon finals, prioritize reliability over size. A stable 7B-32B model served correctly is better than a huge model that fails during demo.

### Required app behavior

The only app change for finals should be:

```env
MODEL_PROVIDER=local
LOCAL_MODEL_BASE_URL=http://localhost:8000/v1
LOCAL_MODEL_NAME=<served-model-name>
```

---

## Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Free OpenRouter model gives weak JSON | App breaks | Add JSON repair/validation and fallback display |
| Evidence files are too long | Token limit errors | Truncate or summarize chunks |
| PDF extraction is poor | Review quality drops | Use text/docx demo evidence for reliable final demo |
| AI hallucination | Wrong compliance claims | Force evidence references and human review language |
| Agno integration takes time | Phase delay | First build direct model call, wrap in Agno after |
| Windows file paths break on Linux | Deployment issue | Use `pathlib.Path` only |

---

## Phase 2 implementation steps

### Step 1: Add evidence storage utilities

Create functions:

```python
create_upload_folder(org_id, framework_id, control_code) -> Path
save_uploaded_files(uploaded_files, destination_folder) -> list[dict]
compute_sha256(path) -> str
write_metadata(metadata, path)
```

### Step 2: Add text extraction

Implement extraction for:

- TXT/MD
- CSV/JSON
- PDF
- DOCX

Save output under `extracted/`.

### Step 3: Add evidence submission page

Add Streamlit UI for upload and metadata.

### Step 4: Add AI provider abstraction

Implement:

```python
class ModelProvider:
    def complete(self, messages: list[dict]) -> str:
        ...
```

Providers:

- `OpenRouterProvider`
- `LocalOpenAICompatibleProvider`

### Step 5: Add Agno evidence review agent

Create an agent that receives:

- Control details.
- Evidence metadata.
- Extracted evidence text.
- Optional mapped controls.

Returns structured JSON.

### Step 6: Validate and persist AI output

- Parse JSON.
- Validate required fields.
- If parsing fails, save raw output and show error.
- Save valid review to `ai_review.json` and database if available.

### Step 7: Build AI review results page

Render:

- Metrics.
- Coverage table.
- Gaps.
- Risk scoring.
- Recommendation.

### Step 8: Connect review to dashboard

Update control status to:

```text
Submitted for Review
```

Do not auto-approve yet.

---

## Phase 2 acceptance criteria

Phase 2 is complete when:

- [ ] User can upload evidence for a selected control.
- [ ] Evidence is stored in a centralized traceable folder.
- [ ] Metadata is saved with upload ID, file hash, and control link.
- [ ] Text extraction works for at least TXT/MD/PDF.
- [ ] AI review can be run from the UI.
- [ ] AI review returns structured output.
- [ ] Preliminary check result is displayed.
- [ ] Coverage score is displayed.
- [ ] Gaps are displayed.
- [ ] Risk score and risk rationale are displayed.
- [ ] Recommended decision is displayed.
- [ ] Review is saved for later human approval.
- [ ] Crosswalk dashboard shows evidence availability for mapped controls.
- [ ] Model provider can switch between OpenRouter and local endpoint using environment variables.

---

## Suggested one-day time budget for Phase 2

| Time | Task |
|---:|---|
| 45 min | Evidence folder structure and metadata |
| 45 min | File upload UI |
| 60 min | Text extraction |
| 60 min | AI provider abstraction and first model call |
| 75 min | Agno evidence review agent and prompt |
| 45 min | Review result rendering |
| 30 min | Save review output and connect status |
| 30 min | Demo polish and error handling |

---

## Phase 2 demo script

1. Open a NIST SP 800-53 control, such as access control or incident response.
2. Upload a policy or sample audit artifact.
3. Show the centralized evidence folder and metadata.
4. Run AI review.
5. Show preliminary check result.
6. Show coverage score and requirement-level findings.
7. Show gaps and recommended remediation.
8. Show risk score.
9. Show recommended decision for the GRC lead.
10. Return to crosswalk dashboard and show mapped frameworks now have evidence available, pending human approval.

---

## Implementation priority

If time is short, prioritize in this order:

1. Upload evidence.
2. Save evidence with traceability.
3. Extract text.
4. AI review prompt.
5. JSON review output.
6. Risk score and gaps display.
7. Evidence history.
8. Agno polish.
9. Database persistence.

Do not let full RAG or perfect extraction block the AI review demo.
