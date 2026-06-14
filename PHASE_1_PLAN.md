# Phase 1 Plan: Framework Library, Crosswalk Mapping, and Dashboards

## Phase goal

Build the core compliance data foundation and Streamlit dashboard for a one-day hackathon MVP.

Phase 1 should let you:

1. Load selected compliance frameworks into the app.
2. Treat NIST SP 800-53 as the primary framework.
3. Map NIST SP 800-53 controls to other frameworks.
4. Show framework coverage, control status, and crosswalk status in dashboards.
5. Prepare the data model so Phase 2 evidence review and Phase 3 RAG/chatbot can plug in cleanly.

This phase should avoid overengineering. The objective is to create a working compliance tracker skeleton with real framework data and visible cross-framework value.

---

## Hackathon constraints

### Local development

- Machine: Windows laptop/desktop.
- UI: Streamlit.
- AI model access during local build: free models through OpenRouter.
- Database: PostgreSQL with pgVector planned, but Phase 1 can start with regular PostgreSQL tables or local JSON/CSV if needed.
- Agent framework: Agno, but not required in Phase 1 except for interface preparation.

### Finals deployment

- Target machine: Linux server/workstation.
- GPU: AMD MI300X.
- Final goal: host models locally on the MI300X and route all AI calls to local inference instead of OpenRouter.
- Keep model access behind a provider abstraction from day one so switching from OpenRouter to local inference is simple.

Suggested design principle:

```text
Streamlit UI -> service layer -> model provider interface
                                  ├── OpenRouter provider for Windows dev
                                  └── Local MI300X provider for finals
```

Even though Phase 1 has little or no AI, set up configuration with environment variables so later phases do not require rewriting the app.

---

## Framework scope

### Primary cybersecurity framework

- NIST SP 800-53

### Additional cybersecurity frameworks

- NIST Cybersecurity Framework 2.0
- PCI-DSS v4
- CIS Controls v8

### AI governance frameworks

- NIST AI Risk Management Framework
- AIUC-1

### Existing resources mentioned

- Open Security Architecture controls:
  - `https://www.opensecurityarchitecture.org/controls/`
- OSA NIST CSF 2:
  - `https://www.opensecurityarchitecture.org/frameworks/nist-csf-2/`
- OSA PCI-DSS v4:
  - `https://www.opensecurityarchitecture.org/frameworks/pci-dss-v4/`
- OSA CIS Controls v8:
  - `https://www.opensecurityarchitecture.org/frameworks/cis-controls-v8/`
- AIUC-1 crosswalks:
  - `https://www.aiuc-1.com/crosswalks`

You already copied selected OSA framework files into the `Frameworks` folder. Phase 1 should use those files first instead of scraping live websites.

---

## Expected Phase 1 demo outcome

By the end of Phase 1, the demo should show:

1. A Streamlit sidebar for navigation only. Do not put the framework selector in the sidebar.
2. An executive dashboard split into two sections: Security Frameworks and AI Governance.
3. A normalized organization risk posture score from 0 to 100, where 100 means lowest risk.
4. Framework-level certification dashboards with target date, days remaining, readiness score, approved controls, pending controls, AI-reviewed controls, submitted controls, and rejected controls.
5. Progress tracking that compares 1 year ago, 3 months ago, and now for risk posture and control completion.
6. A Review Control page where framework selection, filtering, search, review comments, evidence uploads, and control status updates live inside the page.
7. A Framework Mapper page that maps any selected framework control to NIST SP 800-53 and then expands through NIST to related controls in other frameworks.
8. A simple rule: when a NIST SP 800-53 control is approved, mapped controls show projected inherited, satisfied-by-crosswalk, partially satisfied, or related-evidence status.

For Phase 1, mapped controls do not need to be automatically passed by evidence. They should show cross-framework relationship, projected compliance impact, and whether AI review has happened.

---

## Recommended project structure

Use a simple structure that works on Windows and Linux.

```text
Framework Mapping UI/
├── app.py
├── requirements.txt
├── .env.example
├── Frameworks/
│   ├── nist_sp_800_53.*
│   ├── nist_csf_2.*
│   ├── pci_dss_v4.*
│   ├── cis_controls_v8.*
│   ├── nist_ai_rmf.*
│   └── aiuc1.*
├── data/
│   ├── processed/
│   │   ├── frameworks.json
│   │   ├── controls.json
│   │   ├── crosswalk_mappings.json
│   │   ├── framework_targets.json
│   │   └── progress_history.json
│   └── seed/
├── db/
│   ├── schema.sql
│   └── seed.py
├── src/
│   ├── config.py
│   ├── data_loader.py
│   ├── models.py
│   ├── repositories.py
│   ├── crosswalk.py
│   └── dashboard.py
└── docs/
    ├── PHASE_1_PLAN.md
    ├── PHASE_2_PLAN.md
    └── PHASE_3_PLAN.md
```

Since this repo currently has a `Frameworks` folder and `osa-data-main`, you can start minimal and add only the files needed.

---

## Data model for Phase 1

Design the schema so later evidence review can attach to controls.

### `frameworks`

Stores each framework.

| Field | Type | Notes |
|---|---|---|
| `id` | string | Example: `nist_sp_800_53`, `nist_csf_2`, `pci_dss_v4` |
| `name` | string | Human-readable name |
| `version` | string | Example: `Rev 5`, `2.0`, `v4`, `v8` |
| `category` | string | `cybersecurity`, `privacy`, `ai_governance` |
| `source` | string | OSA, NIST, PCI, CIS, AIUC |
| `source_url` | string | URL or local file reference |

### `controls`

Stores all controls from all frameworks.

| Field | Type | Notes |
|---|---|---|
| `id` | string | Internal UUID or deterministic key |
| `framework_id` | string | Foreign key to `frameworks.id` |
| `control_code` | string | Example: `AC-2`, `GV.OC-01`, `3.3.1`, `IG1` |
| `title` | string | Control title |
| `description` | text | Full requirement/control text |
| `family` | string | Example: Access Control, Govern, Identify |
| `level` | string | Optional baseline/tier/category |
| `status` | string | Default `Not Started` |
| `owner` | string | Optional GRC owner |
| `created_at` | datetime | |
| `updated_at` | datetime | |

### `crosswalk_mappings`

Stores framework-to-framework relationships.

| Field | Type | Notes |
|---|---|---|
| `id` | string | Mapping UUID |
| `source_framework_id` | string | Usually `nist_sp_800_53` for Phase 1 |
| `source_control_id` | string | Source control |
| `target_framework_id` | string | NIST CSF 2, PCI-DSS v4, CIS Controls v8, NIST AI RMF, AIUC-1 |
| `target_control_id` | string | Target control |
| `mapping_type` | string | `equivalent`, `partial`, `related`, `inherited` |
| `confidence` | float | 0 to 1. Use 1.0 for curated OSA mappings |
| `rationale` | text | Why the mapping exists |
| `source` | string | OSA, AIUC-1, manual, AI-assisted |

### `control_status`

Optional in Phase 1, but useful if you want organization-specific status separate from framework content.

| Field | Type | Notes |
|---|---|---|
| `id` | string | UUID |
| `control_id` | string | FK to `controls.id` |
| `organization_id` | string | For hackathon, default `demo_org` |
| `status` | string | `Not Started`, `In Progress`, `Submitted`, `Approved`, `Rejected` |
| `status_source` | string | `manual`, `evidence_review`, `crosswalk` |
| `last_updated` | datetime | |

For a hackathon MVP, storing this in JSON or SQLite is acceptable. If time allows, use PostgreSQL immediately because pgVector is required later.

---

## Crosswalk logic

### Phase 1 crosswalk behavior

Implement simple crosswalk propagation rules:

1. User selects a NIST SP 800-53 control.
2. App shows mapped controls in target frameworks.
3. If the NIST control status is `Approved`, mapped controls display as:
   - `Satisfied by NIST SP 800-53 evidence` for equivalent mappings.
   - `Partially satisfied` for partial mappings.
   - `Related evidence available` for related mappings.
4. Do not fully auto-approve target controls in Phase 1. Show them as inherited or projected status to avoid false compliance claims.

Recommended statuses:

```text
Not Started
In Progress
Submitted for Review
Approved
Rejected
Satisfied by Crosswalk
Partially Satisfied by Crosswalk
Related Evidence Available
```

### Mapping confidence

Use confidence levels:

| Source | Suggested confidence |
|---|---:|
| Official/curated OSA mapping | 1.0 |
| Official AIUC-1 crosswalk | 0.9-1.0 |
| Manual mapping by you | 0.7-0.9 |
| AI-assisted mapping without review | 0.4-0.7 |

In the UI, display low-confidence mappings differently so the GRC lead knows they need review.

---

## Dashboard pages

Use Streamlit sidebar navigation only for page selection. Framework selection must live inside the Framework Dashboard and Control Library pages.

### Page 1: Executive dashboard

Purpose: show the organization-level risk posture and split security and AI workstreams.

Sections:

- Security Frameworks
  - NIST SP 800-53
  - NIST Cybersecurity Framework 2.0
  - PCI DSS v4
  - CIS Controls v8
- AI Governance
  - NIST AI Risk Management Framework
  - AIUC-1

Widgets and metrics:

- Overall risk posture score, normalized 0 to 100.
- Overall direct approval %.
- Overall crosswalk-adjusted %.
- Total controls.
- Approved controls.
- Pending controls.
- AI-reviewed controls.
- Progress tracking: 1 year ago, 3 months ago, and now.
- Framework-by-framework table with risk posture, certification readiness, target date, days remaining, approved, pending, and AI-reviewed counts.

Suggested scoring mechanism:

```text
Approved = 100
AI Reviewed = 85
Submitted for Review = 70
In Progress = 45
Not Started = 25
Rejected = 0
Satisfied by Crosswalk = 75
Partially Satisfied by Crosswalk = 45
Related Evidence Available = 35

Risk posture score = average control score across the selected scope
Risk tier:
- 85-100 = Low risk
- 70-84 = Moderate risk
- 50-69 = Elevated risk
- 0-49 = High risk
```

### Page 2: Framework dashboard

Purpose: show certification readiness for one selected framework.

Features:

- Framework selector inside the page.
- Target certification date and days remaining.
- Certification readiness score.
- Risk posture score and risk tier.
- Control metrics:
  - Total controls
  - Pending controls
  - Approved controls
  - AI-reviewed controls
  - Submitted for Review controls
  - Rejected controls
  - In Progress controls
- Progress tracking: 1 year ago, 3 months ago, and now.
- Status breakdown chart.
- Audit control table with status filtering.
- Control detail panel with status update.

### Page 3: Review Control

Purpose: review audit controls and update status from one workflow.

Features:

- Framework selector inside the page.
- Filter by family/category.
- Filter by review status.
- Search by control code/title/description.
- Table with:
  - Control code
  - Title
  - Family/category
  - Status
  - Review count
- Select a control to review.
- Share a review comment.
- Upload supporting evidence files.
- Update control status only from this page.
- Show review history for the selected control.

### Page 4: Framework mapper

Purpose: map any selected framework control to NIST SP 800-53 and visually expand inter-framework relationships.

Features:

- Select source framework.
- Select source control.
- If the source is not NIST SP 800-53, resolve the reverse mapping to NIST SP 800-53.
- Show NIST SP 800-53 anchor control cards.
- Expand from the NIST anchor into related controls in other frameworks.
- Show target framework, target control, mapping type, confidence, projected status, source, and rationale.
- Clearly label AI governance mappings as research preview or validation required.

Remove these Phase 1 pages:

- Crosswalk dashboard
- Mapping coverage

---

## Phase 1 implementation steps

### Step 1: Inventory the framework files

Look inside:

```text
Frameworks/
osa-data-main/
```

Create a short list of available source files:

- NIST SP 800-53 file
- NIST CSF 2 file
- PCI-DSS v4 file
- CIS Controls v8 file
- Any AI framework files
- Any crosswalk/mapping files

Output:

```text
data/source_inventory.md
```

This document helps you avoid wasting hackathon time searching again.

### Step 2: Normalize framework data

Create one normalized format for every framework.

Example JSON:

```json
{
  "framework_id": "nist_sp_800_53",
  "name": "NIST SP 800-53",
  "version": "Rev 5",
  "controls": [
    {
      "control_code": "AC-2",
      "title": "Account Management",
      "family": "Access Control",
      "description": "...",
      "status": "Not Started"
    }
  ]
}
```

Do not spend too much time perfecting parsing. For the hackathon, manually curate 20-50 strong demo controls if full parsing is too slow.

Recommended demo control families:

- Access Control
- Audit and Accountability
- Configuration Management
- Incident Response
- Risk Assessment
- System and Communications Protection
- Supply Chain Risk Management

### Step 3: Normalize crosswalk mappings

Create:

```text
data/processed/crosswalk_mappings.json
```

Start with curated mappings from OSA for:

- NIST SP 800-53 -> NIST CSF 2
- NIST SP 800-53 -> PCI-DSS v4
- NIST SP 800-53 -> CIS Controls v8

For AI mappings, use placeholders only if you cannot verify the source yet. Mark them as `manual_research_needed` or `ai_assisted_unreviewed`.

### Step 4: Create the Streamlit skeleton

Create `app.py` with:

- Sidebar navigation only.
- No framework selector in the sidebar.
- Page functions:
  - `show_executive_dashboard()`
  - `show_framework_dashboard()`
  - `show_control_library()`
  - `show_framework_mapper()`

### Step 5: Build reusable data functions

Create simple functions:

```python
load_frameworks()
load_controls()
load_crosswalk_mappings()
load_framework_targets()
load_progress_history()
get_controls_by_framework(framework_id)
get_mappings_for_control(control_id)
get_mappings_for_target_control(control_id)
calculate_framework_compliance(framework_id)
calculate_framework_certification(framework_id)
calculate_overall_risk_posture(controls)
get_progress_points(framework_id, progress_history)
```

### Step 6: Add simple status management and progress tracking

For Phase 1, use simple local persistence:

- JSON file, or
- SQLite, or
- PostgreSQL.

Recommended if time is tight:

- Use JSON first.
- Add PostgreSQL in Phase 2 or Phase 3 when pgVector is needed.

Status management should support:

- Not Started
- In Progress
- Submitted for Review
- AI Reviewed
- Approved
- Rejected
- Satisfied by Crosswalk
- Partially Satisfied by Crosswalk
- Related Evidence Available

Progress tracking should keep snapshots for:

- 1 year ago
- 3 months ago
- Now

If real historical data is unavailable, seed conservative baseline snapshots and label them as baseline progress estimates.

### Step 7: Add sample demo data

Create a small but high-quality demo dataset.

Minimum suggested size:

| Data | Minimum for demo |
|---|---:|
| NIST SP 800-53 controls | 20-50 |
| NIST CSF 2 controls | 10-30 |
| PCI-DSS v4 controls | 10-30 |
| CIS Controls v8 controls | 10-30 |
| Crosswalk mappings | 30-80 |
| Framework certification targets | One per framework |
| Progress snapshots | 1 year ago, 3 months ago, now |

This is enough to make the dashboard feel real in a hackathon.

---

## AI framework research plan for Phase 1

AI crosswalk data is less straightforward than cybersecurity crosswalks.

### Sources to prioritize

1. AIUC-1 crosswalks:
   - `https://www.aiuc-1.com/crosswalks`
2. NIST AI RMF official resources:
   - NIST AI RMF 1.0
   - NIST AI RMF Playbook
   - NIST AI RMF Generative AI Profile if relevant
3. ISO/IEC 42001 mappings if available, but only include if time allows.
4. MITRE ATLAS for AI threat examples, useful later for RAG, not necessarily Phase 1 mapping.
5. OWASP Top 10 for LLM Applications, useful later for RAG/gap analysis.

### Phase 1 AI mapping recommendation

Do not promise full AI framework crosswalk in Phase 1.

Instead:

- Add NIST AI RMF and AIUC-1 as framework entries.
- Load a small number of AI controls/outcomes.
- Add a few verified AIUC-1 crosswalk mappings if available.
- Display AI mappings as `Research Preview` or `Needs GRC Validation`.

This avoids weak demo claims while still showing the architecture supports AI governance.

---

## Model/provider planning for finals

Even though AI is not central in Phase 1, create config now.

### `.env.example`

```env
APP_ENV=local
MODEL_PROVIDER=openrouter
OPENROUTER_API_KEY=
OPENROUTER_MODEL=meta-llama/llama-3.1-8b-instruct:free
LOCAL_MODEL_BASE_URL=http://localhost:8000/v1
LOCAL_MODEL_NAME=local-mi300x-model
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/grc_dashboard
EVIDENCE_ROOT=./evidence_store
```

### Provider switch

Use this logic later:

```python
if MODEL_PROVIDER == "openrouter":
    use_openrouter_client()
elif MODEL_PROVIDER == "local":
    use_openai_compatible_local_client()
```

For finals on MI300X, prefer an OpenAI-compatible serving layer if available, because Agno and many agent libraries can connect easily.

Possible serving options to evaluate for AMD MI300X:

- vLLM with ROCm support.
- Hugging Face TGI with ROCm support.
- SGLang with ROCm support if compatible.
- llama.cpp only for smaller models; not ideal for showcasing MI300X power.

Recommended finals approach:

```text
Linux + ROCm + vLLM OpenAI-compatible server -> Agno/OpenAI client -> Streamlit app
```

---

## Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Framework parsing takes too long | Dashboard not ready | Manually curate a small normalized demo dataset |
| Crosswalk data incomplete | Weak demo story | Focus on OSA-supported NIST/PCI/CIS/CSF mappings first |
| AI framework mapping unclear | Accuracy risk | Label AI mappings as research/validation required |
| Windows/Linux path differences | Deployment issues | Use `pathlib.Path`, avoid hardcoded backslashes |
| OpenRouter differs from local model | Inconsistent behavior | Use provider abstraction and deterministic prompts later |
| Too much database work | Missed UI deliverable | Use JSON first, migrate to PostgreSQL/pgVector in later phases |

---

## Phase 1 acceptance criteria

Phase 1 is complete when:

- [ ] Framework files are inventoried.
- [ ] A normalized control library exists.
- [ ] NIST SP 800-53 is loaded as the primary framework.
- [ ] At least two additional cybersecurity frameworks are loaded.
- [ ] AI governance frameworks are represented as placeholders or verified research-preview entries.
- [ ] Crosswalk mappings are loaded for at least one target framework.
- [ ] Streamlit app runs locally on Windows.
- [ ] Sidebar navigation does not include a framework selector.
- [ ] Executive dashboard has separate Security Frameworks and AI Governance sections.
- [ ] Executive dashboard shows normalized overall risk posture.
- [ ] Executive dashboard shows progress tracking for 1 year ago, 3 months ago, and now.
- [ ] Framework dashboard shows certification readiness, target date, days remaining, pending, approved, AI-reviewed, submitted, and rejected metrics.
- [ ] Review Control page supports search/filtering, review comments, evidence upload, review history, and status updates.
- [ ] Framework mapper maps any selected framework control to NIST SP 800-53 and expands to related frameworks.
- [ ] Crosswalk-adjusted status is visible but clearly distinguished from direct approval.
- [ ] Config exists for switching from OpenRouter to local MI300X model serving later.

---

## Suggested one-day time budget for Phase 1

| Time | Task |
|---:|---|
| 30 min | Inventory framework files and decide demo scope |
| 60 min | Normalize controls, mappings, targets, and progress snapshots into JSON |
| 45 min | Build Streamlit navigation without sidebar framework selector |
| 60 min | Build executive dashboard with risk posture and security/AI sections |
| 60 min | Build framework dashboard, progress tracking, and control status management |
| 60 min | Build Framework Mapper with reverse and inter-framework expansion |
| 30 min | Add sample statuses, AI-reviewed markers, and demo polish |
| 30 min | Test on Windows and document run command |

---

## Phase 1 demo script

1. Open the Streamlit dashboard.
2. Show overall risk posture and progress trend from 1 year ago, 3 months ago, and now.
3. Open the Security Frameworks section and show NIST SP 800-53 certification readiness.
4. Select a framework in the Framework Dashboard and show days remaining, pending controls, approved controls, and AI-reviewed controls.
5. Open an important control such as account management, audit logging, incident response, or risk assessment.
6. Mark the NIST control as approved or AI reviewed.
7. Open the Framework Mapper and show how the selected control maps to NIST SP 800-53 and expands to other frameworks.
8. Explain that Phase 2 will add AI evidence review before final approval.

---

## Implementation priority

If time is short, prioritize in this order:

1. Normalized data.
2. Framework certification targets and progress snapshots.
3. Executive risk posture metrics.
4. Framework dashboard.
5. Review Control workflow.
6. Framework mapper.
7. AI framework placeholders.
8. Database integration.

Do not let database setup or full parsing block the dashboard demo.
