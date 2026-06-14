# Phase 4 Plan: Reverse and Inter-Framework Mapping Research

## Phase goal

Extend the Framework Mapper beyond the Phase 1 NIST SP 800-53-centered crosswalk. Phase 4 should support reverse mapping and inter-framework mapping so a control from any loaded framework can be mapped to NIST SP 800-53 and then expanded to other frameworks.

---

## Why this is needed

Phase 1 supports this direction:

```text
NIST SP 800-53 -> NIST CSF 2 / PCI DSS v4 / CIS Controls v8 / AI frameworks
```

Phase 4 should support:

```text
Any framework control -> NIST SP 800-53 -> any related framework control
```

This enables research workflows such as:

- Start from a PCI DSS requirement and find the related NIST SP 800-53 controls.
- Start from a CIS Control and find related NIST CSF 2.0 outcomes.
- Start from an AI governance control and identify cybersecurity controls that may provide supporting evidence.
- Build a richer mapping graph for future RAG, evidence review, and certification planning.

---

## Research sources

Use Linkup MCP or another research MCP where available.

Prioritized sources:

1. Linkup MCP research queries for framework crosswalks.
2. AIUC-1 crosswalks:
   - `https://www.aiuc-1.com/crosswalks`
3. NIST AI RMF official resources:
   - NIST AI RMF 1.0
   - NIST AI RMF Playbook
   - NIST AI RMF Generative AI Profile
4. NIST Cybersecurity Framework 2.0 Informative References.
5. PCI DSS v4.0.1 testing and mapping guidance.
6. CIS Controls v8 mappings and implementation groups.
7. ISO/IEC 42001 mapping resources if time allows.
8. OWASP Top 10 for LLM Applications for AI application control context.
9. MITRE ATLAS for AI threat examples and evidence linkage.

---

## Mapping graph requirements

Create a mapping graph with directional edges:

```text
source_framework_id
source_control_id
target_framework_id
target_control_id
mapping_type
confidence
rationale
source
research_status
validated_by
validated_at
```

Supported mapping types:

- `equivalent`
- `partial`
- `related`
- `inherited`
- `supports`
- `evidence_for`

Supported research statuses:

- `curated`
- `osa_verified`
- `aiuc_verified`
- `linkup_researched`
- `ai_assisted_unreviewed`
- `manual_research_needed`

---

## Phase 4 implementation steps

### Step 1: Add reverse mapping resolution

Implement a function that can resolve any selected control back to NIST SP 800-53.

Expected behavior:

```text
PCI DSS 7.2.1 -> NIST SP 800-53 AC-02, AC-03, AC-06
CIS Control 5.1 -> NIST SP 800-53 CM-02, CM-06
NIST CSF GV.RM-01 -> NIST SP 800-53 RA-01, PM-09
```

### Step 2: Add inter-framework expansion

After resolving to NIST SP 800-53, expand to other frameworks.

Example:

```text
PCI DSS 7.2.1
└── NIST SP 800-53 AC-02
    ├── NIST CSF 2.0 PR.AA-01
    ├── CIS Controls v8 6.3
    └── NIST AI RMF MANAGE-1.1, if AI relevance is validated
```

### Step 3: Add Linkup MCP research workflow

Use Linkup MCP to research missing or weak mappings.

For each candidate mapping, store:

- Query used.
- Source URL or citation.
- Extracted rationale.
- Confidence score.
- Validation status.
- Human review flag.

### Step 4: Add mapping confidence and validation workflow

Confidence should reflect source quality:

| Source | Confidence |
|---|---:|
| Official curated mapping | 0.95-1.00 |
| OSA verified mapping | 0.90-1.00 |
| AIUC-1 verified crosswalk | 0.90-1.00 |
| Linkup-researched official source | 0.75-0.95 |
| AI-assisted without review | 0.40-0.70 |
| Manual research needed | 0.00-0.40 |

### Step 5: Update Framework Mapper UI

The Framework Mapper should show:

- Selected source framework/control.
- Reverse path to NIST SP 800-53.
- NIST anchor controls.
- Expanded inter-framework mappings.
- Mapping confidence.
- Research status.
- Source citation.
- Validation status.

### Step 6: Add export support

Export mapping graph as:

- JSON
- CSV
- Optional GraphML for graph visualization

---

## Phase 4 acceptance criteria

Phase 4 is complete when:

- [ ] Any loaded framework control can resolve to at least one NIST SP 800-53 anchor where a mapping exists.
- [ ] NIST anchors can expand to related controls in other frameworks.
- [ ] Linkup MCP research workflow is documented or integrated.
- [ ] Mapping records include source citation, confidence, research status, and validation fields.
- [ ] Framework Mapper displays reverse and inter-framework paths clearly.
- [ ] AI governance mappings remain clearly labeled as research preview until validated.
- [ ] Mapping graph can be exported for audit or research review.
