# Pre-Release QA Checklist (`CHK-DOC-001`)

> Companion 1-page reusable checklist for **SOP-DOC-001 v2.0** (*Technical Documentation Review, Approval, and Release SOP*). Copy this checklist into Pull Request descriptions or attach the signed PDF/DOCX to the Gate 4 release ticket.

## Release Metadata

| Field | Value | Field | Value |
| --- | --- | --- | --- |
| **Document ID & Title** | `_________________` | **Target Version / Git Tag** | `_________________` |
| **Change Ticket / PR URL** | `_________________` | **Release Tier** | `[ ] Major  [ ] Minor  [ ] Patch  [ ] Hotfix` |
| **Author / Tech Writer** | `_________________` | **Compliance Flagged?** | `[ ] Yes (Legal Req.)  [ ] No` |
| **Technical SME** | `_________________` | **Target Release Date** | `YYYY-MM-DD` |

---

## A. Scope & Document Control (Gate 0 / Gate 4)

- [ ] **A1** *(Gate 0)*: Change ticket logged with Document ID, product version, and Release Tier (Major / Minor / Patch / Hotfix).
- [ ] **A2** *(Gate 4)*: Document Control block updated (incremented Version, Effective Date, Owner, Revision History row).
- [ ] **A3** *(Gate 5)*: Superseded version archival plan or OBSOLETE withdrawal action recorded for Gate 5.

## B. Technical Accuracy & Live Verification (Gate 1 / Gate 2)

- [ ] **B1** *(Gate 1)*: Every documented CLI command, API request, flag, and UI procedure executed against a live build.
- [ ] **B2** *(Gate 1)*: Zero invented parameters, unverified metrics, or unfinished placeholder copy/missing visuals.
- [ ] **B3** *(Gate 2)*: Architecture diagrams, tables, and code payloads match current production behavior and schemas.
- [ ] **B4** *(Gate 2)*: Independent Technical SME Pull Request approval recorded with tested build/commit SHA.

## C. Editorial, Formatting & Accessibility (Gate 3)

- [ ] **C1** *(Gate 3)*: Uses active voice, imperative task steps, bold UI labels, and monospace commands/paths/identifiers.
- [ ] **C2** *(Gate 3)*: Zero spelling/grammar defects; product names and terms match the approved terminology glossary.
- [ ] **C3** *(Gate 3)*: Semantic heading hierarchy (no skipped heading levels) and descriptive alt text on every image/SVG.
- [ ] **C4** *(Gate 3)*: High-contrast visuals, scannable tables, and self-descriptive link labels (no bare 'click here' links).

## D. Build, Link & Pagination Integrity (Gate 1 / Gate 3)

- [ ] **D1** *(Gate 1)*: Strict documentation build and style/schema linters exit cleanly with 0 errors and 0 warnings.
- [ ] **D2** *(Gate 1)*: 100% of internal anchors, relative file paths, and external reference URLs verified reachable.
- [ ] **D3** *(Gate 3)*: Rendered HTML, DOCX, and PDF outputs inspected: 0 clipped tables, 0 orphan headings, 0 SVG overlaps.
- [ ] **D4** *(Gate 3)*: PDF nested outline bookmarks and Word TOC / running PAGE-NUMPAGES fields verified functional.

## E. Security, Privacy & Compliance (Gate 3 / Gate 4)

- [ ] **E1** *(Gate 3)*: All API keys, tokens, credentials, internal hostnames, and personal data redacted from examples/logs.
- [ ] **E2** *(Gate 3)*: Required safety callouts, privacy/licensing notices, and Compliance/Legal sign-off recorded (if flagged).
- [ ] **E3** *(Gate 4)*: Segregation of Duties verified: Author is not the sole Technical SME or sole Release Approver.

## F. Release Readiness & Audit Packet (Gate 4 / Gate 5)

- [ ] **F1** *(Gate 4)*: Latest PR commit SHA matches the SHA approved at Gates 2 and 3 (zero unreviewed late edits).
- [ ] **F2** *(Gate 5)*: Audit Packet destination, Git release tag format, and 24-hour live smoke-check owner assigned.

---

## Formal Waiver (Only If Non-Critical Gate 3 Item Deferred — Max 14 Calendar Days)

- **Waived Item ID:** `____` | **Remediation Ticket:** `________` | **Expiry Date (`<= 14d`):** `YYYY-MM-DD` | **Doc Owner Approval:** `____________`
- *Note: Waivers are strictly prohibited for items B1–B4, E1–E3, and F1.*

## Gate Sign-Off Record

| Gate / Role | Reviewer Name | Decision | Date / Commit SHA |
| --- | --- | --- | --- |
| **Gate 2 — Technical SME** | | `[ ] Approved  [ ] Changes Req.` | |
| **Gate 3 — Editorial & Compliance QA** | | `[ ] Passed    [ ] Failed` | |
| **Gate 4 — Release Approver** | | `[ ] Approved  [ ] Hold` | |
