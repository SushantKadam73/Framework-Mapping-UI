# Phase 1 Source Inventory

## Local framework files

| Framework | Local file | Controls loaded | Notes |
|---|---|---:|---|
| NIST SP 800-53 | Frameworks/NIST SP 800 53.json | 171 | Primary NIST SP 800-53 control library |
| NIST Cybersecurity Framework 2.0 | Frameworks/nist-csf-2.json | 106 | Loaded from OSA local copy |
| PCI DSS v4 | Frameworks/pci-dss-v4.json | 74 | Loaded from OSA local copy |
| CIS Controls v8 | Frameworks/cis-controls-v8.json | 171 | Loaded from OSA local copy |
| NIST AI Risk Management Framework | manual_research_needed | 4 | Phase 1 placeholder controls; AI mappings require GRC validation |
| AIUC-1 | https://www.aiuc-1.com/crosswalks | 3 | Phase 1 placeholder controls; AI mappings require GRC validation |

## Mapping files

| Source | Target framework | Mapping count | Source label |
|---|---|---:|---|
| NIST SP 800-53 | NIST Cybersecurity Framework 2.0 | 253 | OSA or manual_research_needed |
| NIST SP 800-53 | PCI DSS v4 | 188 | OSA or manual_research_needed |
| NIST SP 800-53 | CIS Controls v8 | 351 | OSA or manual_research_needed |
| NIST SP 800-53 | NIST AI Risk Management Framework | 8 | OSA or manual_research_needed |
| NIST SP 800-53 | AIUC-1 | 8 | OSA or manual_research_needed |

## Mapping files found

- `Frameworks/nist-csf-2.json` contains NIST CSF 2.0 clauses with SP 800-53 control arrays.
- `Frameworks/pci-dss-v4.json` contains PCI DSS v4.0.1 requirements with SP 800-53 control arrays.
- `Frameworks/cis-controls-v8.json` contains CIS Controls v8 safeguards with SP 800-53 control arrays.
- `Frameworks/NIST SP 800 53.json` contains the primary NIST SP 800-53 control library.
- AI governance mappings are marked as research preview and should be replaced with verified AIUC-1 or NIST AI RMF crosswalks.
