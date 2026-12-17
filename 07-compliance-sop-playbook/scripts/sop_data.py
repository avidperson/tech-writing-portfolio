"""Single-source structured dataset for SOP-DOC-001:
'Technical Documentation Review, Approval, and Release SOP' (v2.0).

Consumed by scripts/build_sop.py to generate both the editable Word (.docx)
and cleanly paginated bookmarked PDF deliverables from identical content.
"""

from __future__ import annotations

DOC_META = {
    "doc_id": "SOP-DOC-001",
    "title": "Technical Documentation Review, Approval, and Release SOP",
    "subtitle": "Controlled Governance Procedure for Authoring, Verification, Sign-Off, and Publication",
    "version": "2.0",
    "status": "EFFECTIVE",
    "owner": "Head of Technical Documentation",
    "approver": "VP of Engineering & Director of Quality Compliance",
    "effective_date": "2026-12-13",
    "review_cycle": "Annual (12 Months — Next Review: 2027-12-13)",
    "classification": "Internal — Controlled Document",
    "standards": "ISO 9001:2015 (Clause 7.5 Documented Information); SOC 2 (CC8.1 Change Management)",
    "companion_checklist": "CHK-DOC-001 (Pre-Release QA Checklist — checklist/pre-release-qa-checklist.pdf)",
    "flowchart_ref": "FIG-DOC-001 (diagrams/doc-release-lifecycle-flowchart.svg)",
}

DOC_CONTROL_ROWS = [
    ("Document ID", "SOP-DOC-001", "Version", "2.0 (Effective)"),
    ("Document Owner", "Head of Technical Documentation", "Approval Authority", "VP of Engineering; Director of Quality Compliance"),
    ("Effective Date", "2026-12-13", "Review Cycle", "Annual (Next Scheduled Review: 2027-12-13)"),
    ("Classification", "Internal — Controlled Document", "Supersedes", "SOP-DOC-001 v1.1 (Effective 2025-11-01)"),
    ("Normative Alignment", "ISO 9001:2015 Clause 7.5; SOC 2 CC8.1", "Companion Artifacts", "FIG-DOC-001 Flowchart; CHK-DOC-001 QA Checklist"),
]

# RACI matrix rows: (Activity, Author, SME, QA, Compliance, Approver, Owner)
# Governance invariant: Every row MUST have exactly one 'A' (Accountable).
RACI_COLUMNS = [
    "Lifecycle Activity / Gate",
    "Author / Writer",
    "Technical SME",
    "Editorial & QA",
    "Compliance / Legal",
    "Release Approver",
    "Doc Owner",
]

RACI_ROWS = [
    ("G0: Log change ticket & classify release tier", "R", "C", "I", "I", "I", "A"),
    ("G1: Draft content, run local verification & CI lint", "R", "C", "I", "I", "I", "A"),
    ("G2: Verify technical accuracy, APIs, CLI & configs", "C", "R", "I", "I", "I", "A"),
    ("G3: Conduct style, terminology & accessibility QA", "C", "I", "R", "C", "I", "A"),
    ("G3: Review security redaction & regulatory language", "C", "C", "C", "R", "I", "A"),
    ("G4: Audit Pre-Release QA Checklist & grant sign-off", "C", "I", "C", "I", "R", "A"),
    ("G5: Tag version, deploy live docs & archive packet", "R", "I", "C", "I", "A", "I"),
    ("Post-Release: Execute 24-hour live smoke verification", "R", "I", "C", "I", "A", "I"),
    ("Exception: Approve Emergency Hotfix fast-track", "R", "C", "I", "C", "A", "I"),
    ("Exception: Complete 48-hour retroactive full QA", "R", "R", "R", "C", "I", "A"),
    ("Exception: Approve time-bound gate waiver (<= 14d)", "C", "C", "C", "C", "R", "A"),
    ("Lifecycle: Annual review & obsolete withdrawal", "R", "C", "C", "C", "I", "A"),
]

SECTIONS = [
    {
        "num": "1",
        "id": "sec-1",
        "title": "1. Purpose & Scope",
        "subsections": [
            {
                "id": "sec-1-1",
                "title": "1.1 Purpose",
                "blocks": [
                    {
                        "type": "p",
                        "text": (
                            "This Standard Operating Procedure (SOP) establishes mandatory review, approval, "
                            "release, exception-handling, and archival controls for all customer-facing and "
                            "internally regulated technical documentation. It ensures every published artifact "
                            "is technically verified against live systems, conforms to corporate editorial and "
                            "accessibility standards, retains an auditable sign-off trail, and prevents "
                            "unapproved or obsolete content from reaching external users."
                        ),
                    },
                    {
                        "type": "callout",
                        "kind": "policy",
                        "title": "POLICY MANDATE: Controlled Release Requirement",
                        "text": (
                            "No controlled technical document may be published to production portals, "
                            "customer download libraries, or regulatory submission packets without passing "
                            "Gates 0 through 4 or executing the documented Emergency Hotfix path (Section 5.1)."
                        ),
                    },
                ],
            },
            {
                "id": "sec-1-2",
                "title": "1.2 Covered Documentation Classes & Release Tiers",
                "blocks": [
                    {
                        "type": "p",
                        "text": (
                            "This SOP applies to all full-time writers, contract writers, engineering Subject "
                            "Matter Experts (SMEs), QA reviewers, legal/compliance reviewers, and release "
                            "approvers who author, review, or publish any documentation class listed in Table 1."
                        ),
                    },
                    {
                        "type": "table",
                        "caption": "Table 1: In-Scope Documentation Classes and Mandatory Gate Coverage",
                        "headers": [
                            "Documentation Class",
                            "Examples",
                            "Typical Release Tier",
                            "Required Gates",
                            "Compliance Sign-Off",
                        ],
                        "rows": [
                            [
                                "Product & User Guides",
                                "Admin manuals, quickstarts, setup guides, UI help",
                                "Major / Minor",
                                "G0–G5 (Full)",
                                "If regulatory/safety impact",
                            ],
                            [
                                "API & SDK References",
                                "OpenAPI specs, endpoint guides, CLI references",
                                "Major / Minor",
                                "G0–G5 (Full)",
                                "If auth/data privacy changes",
                            ],
                            [
                                "Hardware & Engineering Manuals",
                                "Datasheets, wiring handbooks, safety procedures",
                                "Major",
                                "G0–G5 (Full)",
                                "Mandatory (Safety & Legal)",
                            ],
                            [
                                "Release Notes & Changelogs",
                                "Customer release notes, migration/breaking notices",
                                "Minor / Patch",
                                "G0–G5 (Full)",
                                "If breaking/CVE disclosure",
                            ],
                            [
                                "Controlled SOPs & Runbooks",
                                "Operational playbooks, incident response SOPs",
                                "Major / Minor",
                                "G0–G5 (Full)",
                                "Mandatory (Quality/Compliance)",
                            ],
                            [
                                "Typographical / Broken-Link Fixes",
                                "Non-technical spelling fixes, corrected anchor links",
                                "Patch",
                                "G0, G1, G3, G4, G5",
                                "Not required (Zero spec change)",
                            ],
                        ],
                        "widths": [1.3, 1.75, 0.95, 1.1, 1.4],
                    },
                ],
            },
            {
                "id": "sec-1-3",
                "title": "1.3 Exclusions (Out of Scope)",
                "blocks": [
                    {
                        "type": "bullets",
                        "items": [
                            "Informal engineering scratchpads, personal notes, sprint retrospectives, and internal RFC drafts marked non-production.",
                            "Marketing collateral, sales pitch decks, press releases, and paid advertising copy (governed by Brand & Legal Marketing Review).",
                            "Inline source-code comments not compiled into customer-facing SDK or API reference output.",
                            "Individual customer support ticket replies (however, reusable Knowledge Base articles derived from tickets are in scope).",
                        ],
                    },
                ],
            },
        ],
    },
    {
        "num": "2",
        "id": "sec-2",
        "title": "2. Definitions & Acronyms",
        "subsections": [
            {
                "id": "sec-2-1",
                "title": "2.1 Controlled Vocabulary",
                "blocks": [
                    {
                        "type": "p",
                        "text": (
                            "Table 2 defines authoritative governance terms used throughout this SOP and its "
                            "companion Pre-Release QA Checklist (CHK-DOC-001)."
                        ),
                    },
                    {
                        "type": "table",
                        "caption": "Table 2: Standard Definitions and Acronyms",
                        "headers": ["Term / Acronym", "Authoritative Definition"],
                        "rows": [
                            ["Audit Packet", "Immutable archive bundle stored at Gate 5 containing the signed release ticket, PR diff, CI build/link logs, SME and QA approvals, completed CHK-DOC-001 checklist, and final published artifact hashes."],
                            ["Controlled Document", "Any versioned document governed by formal review, approval, unique ID tracking, retention, and obsolete-withdrawal rules under this SOP."],
                            ["Documentation Owner", "Accountable functional lead (Head of Technical Documentation or delegate) responsible for SOP compliance, waiver sign-off, and annual review scheduling."],
                            ["Emergency Hotfix", "Expedited publication triggered exclusively by Severity-1 customer outages, active security CVEs, or urgent safety/regulatory corrections, subject to mandatory 48-hour retroactive QA."],
                            ["Major / Minor / Patch", "Semantic release tiers: Major (vX.0) introduces structural rewrites, breaking changes, or new products; Minor (vX.Y) adds features or procedures; Patch fixes typos, formatting, or broken links without altering technical meaning."],
                            ["Obsolete Document", "Any superseded or retired document removed from active portals and watermarked 'OBSOLETE — ARCHIVAL REFERENCE ONLY' in controlled storage."],
                            ["Quality Gate (G0–G5)", "Mandatory lifecycle checkpoint with explicit entry criteria, verification tasks, auditable evidence, and pass/fail exit criteria that must clear before work advances."],
                            ["RACI Matrix", "Responsibility assignment grid defining who is Responsible (R), Accountable (A), Consulted (C), and Informed (I) for each controlled activity."],
                            ["Release Approver", "Designated engineering or documentation leader authorized to audit Gate 1–3 evidence and issue final release sign-off at Gate 4."],
                            ["Technical SME", "Subject Matter Expert (software engineer, hardware architect, or QA engineer) qualified to verify factual accuracy of commands, APIs, ratings, and system behaviors."],
                            ["Waiver (Deviation)", "Time-bound, formally logged authorization permitting release despite a non-critical editorial or tooling defect, expiring within 14 calendar days."],
                        ],
                        "widths": [1.55, 4.95],
                    },
                ],
            },
        ],
    },
    {
        "num": "3",
        "id": "sec-3",
        "title": "3. Roles, Responsibilities & RACI Matrix",
        "subsections": [
            {
                "id": "sec-3-1",
                "title": "3.1 Role Charters & Segregation of Duties",
                "blocks": [
                    {
                        "type": "p",
                        "text": (
                            "Clear separation between authoring, technical verification, editorial QA, and "
                            "release authorization prevents single-point blind spots and satisfies SOC 2 CC8.1 "
                            "independent review controls."
                        ),
                    },
                    {
                        "type": "bullets",
                        "items": [
                            "Author / Technical Writer: Researches requirements, authors structured source files in Git/CCMS, verifies procedures against live builds, resolves review comments, and executes release tagging once approved.",
                            "Technical SME: Independently validates every technical claim, CLI flag, API payload, electrical/performance spec, and edge-case constraint; blocks Gate 2 until inaccuracies are resolved.",
                            "Editorial & Compliance QA Reviewer: Audits alignment with the corporate style guide, terminology glossary, WCAG 2.1 AA accessibility basics, broken links, and Pre-Release QA Checklist items.",
                            "Compliance / Legal Reviewer: Reviews security disclosures, credential redaction, licensing notices, privacy statements, and safety warnings whenever triggered by Table 1.",
                            "Release Approver: Confirms all preceding gate evidence is complete and unaltered, verifies zero unwaived blockers, and grants formal Gate 4 sign-off.",
                            "Documentation Owner: Holds ultimate accountability (A) for process integrity, SLA escalations, waiver governance, and annual review completion.",
                        ],
                    },
                    {
                        "type": "callout",
                        "kind": "audit",
                        "title": "AUDIT REQUIREMENT: Segregation of Duties",
                        "text": (
                            "An Author must never self-approve Gate 2 (Technical SME Review) or Gate 4 (Final "
                            "Release Approval) on any Major or Minor release. On Patch releases (typo/link-only), "
                            "at least one independent reviewer (Editorial QA or Release Approver) must sign off."
                        ),
                    },
                ],
            },
            {
                "id": "sec-3-2",
                "title": "3.2 Lifecycle RACI Matrix",
                "blocks": [
                    {
                        "type": "p",
                        "text": (
                            "Table 3 assigns role accountability across all six quality gates and exception "
                            "workflows. Exactly one role is Accountable (A) per activity to eliminate ambiguous ownership."
                        ),
                    },
                    {
                        "type": "raci",
                        "caption": "Table 3: Documentation Lifecycle RACI Responsibility Matrix",
                        "headers": RACI_COLUMNS,
                        "rows": RACI_ROWS,
                    },
                    {
                        "type": "p",
                        "text": (
                            "Legend: R = Responsible (executes the task); A = Accountable (holds final ownership "
                            "and audit authority — strictly one per row); C = Consulted (provides mandatory "
                            "two-way technical or policy input); I = Informed (receives status or release notice)."
                        ),
                    },
                ],
            },
        ],
    },
    {
        "num": "4",
        "id": "sec-4",
        "title": "4. Numbered Review & Release Gates",
        "subsections": [
            {
                "id": "sec-4-0",
                "title": "4.1 End-to-End Quality Gate Summary",
                "blocks": [
                    {
                        "type": "p",
                        "text": (
                            "Every standard documentation change progresses sequentially through Gates 0 to 5 "
                            "(see Appendix A for the visual process flowchart). Work that fails any decision "
                            "checkpoint returns to Gate 1 with a logged defect list before re-entering review."
                        ),
                    },
                    {
                        "type": "table",
                        "caption": "Table 4: Summary of Numbered Quality Gates, SLAs, and Exit Evidence",
                        "headers": ["Gate", "Gate Name", "Primary Executor", "Mandatory Exit Evidence", "Target SLA"],
                        "rows": [
                            ["Gate 0", "Intake & Classification", "Author / Writer", "Change ticket ID, release tier, assigned SME & Approver", "1 Business Day"],
                            ["Gate 1", "Authoring & Self-Check", "Author / Writer", "Feature branch PR, local build log, 0 CI lint/link errors", "Per sprint plan"],
                            ["Gate 2", "Technical SME Review", "Technical SME", "Signed SME PR approval + resolved technical threads", "3 Business Days"],
                            ["Gate 3", "Editorial & Compliance QA", "QA & Compliance", "Completed CHK-DOC-001 checklist + Legal OK (if required)", "2 Business Days"],
                            ["Gate 4", "Final Release Approval", "Release Approver", "Timestamped Release Approver sign-off on release ticket", "1 Business Day"],
                            ["Gate 5", "Publish, Archive & Verify", "Author / Approver", "Git release tag, live URL smoke test, archived Audit Packet", "Within 24 Hours"],
                        ],
                        "widths": [0.65, 1.45, 1.15, 2.3, 0.95],
                    },
                ],
            },
            {
                "id": "sec-4-1",
                "title": "4.2 Gate 0 — Intake & Impact Classification",
                "blocks": [
                    {
                        "type": "p",
                        "text": "Entry Criteria: Product release ticket, engineering RFC, customer defect report, or scheduled annual review trigger.",
                    },
                    {
                        "type": "steps",
                        "items": [
                            "Create a tracked change ticket (Jira/GitHub Issue) referencing the Document ID and target product version.",
                            "Classify the release tier as Major, Minor, Patch, or Emergency Hotfix using Table 1 criteria.",
                            "Identify whether Compliance/Legal sign-off is required (mandatory for safety warnings, security CVEs, privacy/auth changes, and controlled SOP updates).",
                            "Assign a named Technical SME, Editorial QA Reviewer, and Release Approver directly in the ticket metadata.",
                        ],
                    },
                    {
                        "type": "p",
                        "text": "Exit Criteria: Ticket contains release tier, target ship date, compliance flag, and named reviewers. If classified as Emergency Hotfix, immediately branch to Section 5.1.",
                    },
                ],
            },
            {
                "id": "sec-4-2",
                "title": "4.3 Gate 1 — Authoring & Automated Self-Check",
                "blocks": [
                    {
                        "type": "p",
                        "text": "Entry Criteria: Approved Gate 0 ticket with scoped requirements and access to a staging environment or verified specification.",
                    },
                    {
                        "type": "steps",
                        "items": [
                            "Branch from the protected main documentation branch using the naming convention docs/<ticket-id>-<short-slug>.",
                            "Author or update structured content using approved templates, active voice, imperative task steps, bold UI labels, and monospace code/path formatting.",
                            "Execute every documented CLI command, API request, or UI procedure against a live test build; replace any unverified assumption with verified output.",
                            "Run local and CI automated checks (strict build, spell/style linter, internal/external link verification, and schema/DTD validation where applicable).",
                            "Redact all credentials, tokens, internal hostnames, and personal data; confirm zero placeholder text remains.",
                            "Open a Pull Request linking the Gate 0 ticket, attaching build verification output, and requesting Gate 2 review.",
                        ],
                    },
                    {
                        "type": "p",
                        "text": "Exit Criteria: Open Pull Request with passing CI status (0 build warnings, 0 broken links) and verified test evidence attached.",
                    },
                ],
            },
            {
                "id": "sec-4-3",
                "title": "4.4 Gate 2 — Technical SME Accuracy Review",
                "blocks": [
                    {
                        "type": "p",
                        "text": "Entry Criteria: Gate 1 Pull Request with green CI checks (skipped only for verified Patch typo/link-only fixes carrying zero technical alterations).",
                    },
                    {
                        "type": "steps",
                        "items": [
                            "Audit all technical parameters, CLI flags, API request/response schemas, default values, error codes, limits, and architecture diagrams against current engineering code or lab measurements.",
                            "Log every factual inaccuracy, missing prerequisite, or edge-case omission as an explicit review comment on the Pull Request.",
                            "If inaccuracies are found, set review status to Request Changes; the Author resolves every comment at Gate 1 and requests re-verification.",
                            "Once 100% of technical threads are resolved, submit a formal Pull Request Approval noting the tested build or commit SHA.",
                        ],
                    },
                    {
                        "type": "p",
                        "text": "Exit Criteria: Recorded Technical SME approval on the PR with zero unresolved technical comments (Target SLA: 3 business days).",
                    },
                ],
            },
            {
                "id": "sec-4-4",
                "title": "4.5 Gate 3 — Editorial, Accessibility & Compliance QA",
                "blocks": [
                    {
                        "type": "p",
                        "text": "Entry Criteria: Gate 2 Technical SME approval recorded (or Gate 1 completion for Patch-only edits).",
                    },
                    {
                        "type": "steps",
                        "items": [
                            "Audit grammar, clarity, active voice, heading hierarchy, table formatting, and alignment with the approved terminology glossary.",
                            "Verify accessibility fundamentals: descriptive alt text on all images/diagrams, semantic headings without skipped levels, self-descriptive link text, and high-contrast visuals.",
                            "Inspect rendered previews (HTML portal, DOCX, and paginated PDF) for clipped tables, orphan headings, broken bookmarks, or overlapping SVG labels.",
                            "If the Gate 0 compliance flag is set, route the PR to Compliance/Legal to verify safety notices, privacy disclosures, licensing attributions, and credential redaction.",
                            "Complete and attach the companion 1-page Pre-Release QA Checklist (CHK-DOC-001) to the release ticket.",
                        ],
                    },
                    {
                        "type": "callout",
                        "kind": "policy",
                        "title": "POLICY MANDATE: Post-QA Technical Edits Re-Trigger Gate 2",
                        "text": (
                            "If Gate 3 editorial or legal revisions alter any technical value, code snippet, "
                            "warning threshold, or operational sequence, the PR must return to the Technical SME "
                            "for incremental Gate 2 re-approval before advancing to Gate 4."
                        ),
                    },
                    {
                        "type": "p",
                        "text": "Exit Criteria: Signed Editorial QA approval, completed CHK-DOC-001 checklist with zero unwaived failures, and Legal/Compliance sign-off when flagged (Target SLA: 2 business days).",
                    },
                ],
            },
            {
                "id": "sec-4-5",
                "title": "4.6 Gate 4 — Final Release Approval & Sign-Off",
                "blocks": [
                    {
                        "type": "p",
                        "text": "Entry Criteria: Cleared Gate 2 and Gate 3 approvals, green CI pipeline on the latest commit SHA, and completed CHK-DOC-001 checklist.",
                    },
                    {
                        "type": "steps",
                        "items": [
                            "Verify that the approved commit SHA matches the latest commit on the PR (no unreviewed force-pushes or late edits after sign-off).",
                            "Confirm Document Control metadata (Document ID, incremented Version, Effective Date, Revision History row) is complete and accurate.",
                            "Validate any active Formal Waiver (Section 5.2) has Documentation Owner approval and an expiration date within 14 calendar days.",
                            "Record explicit Release Approval in the release ticket and merge-protection approval check; if any criterion fails, place the release on HOLD and return a defect log to Gate 1.",
                        ],
                    },
                    {
                        "type": "p",
                        "text": "Exit Criteria: Immutable timestamped Release Approver sign-off authorizing merge and production publication (Target SLA: 1 business day).",
                    },
                ],
            },
            {
                "id": "sec-4-6",
                "title": "4.7 Gate 5 — Controlled Publication, Archival & Post-Release Verification",
                "blocks": [
                    {
                        "type": "p",
                        "text": "Entry Criteria: Recorded Gate 4 Release Approval (or Emergency Hotfix authorization under Section 5.1).",
                    },
                    {
                        "type": "steps",
                        "items": [
                            "Merge the approved PR to main and create an annotated Git release tag following doc/<doc-id>-v<MAJOR>.<MINOR>.",
                            "Trigger the automated deployment pipeline to publish HTML portals, PDF packages, or DOCX distributions to the production target.",
                            "Assemble and store the immutable Audit Packet (PR diff, CI logs, SME/QA/Approver sign-offs, CHK-DOC-001 checklist, and SHA-256 hashes of released PDFs/DOCX files) in the controlled compliance repository.",
                            "Within 24 hours of release, complete a live smoke check verifying public URLs, PDF bookmarks, search indexing, and download integrity.",
                            "Publish the customer or internal release notification linking the new version and summarizing key changes; close the Gate 0 ticket.",
                        ],
                    },
                    {
                        "type": "p",
                        "text": "Exit Criteria: Live deployment verified within 24 hours, Audit Packet archived, and superseded versions marked OBSOLETE.",
                    },
                ],
            },
        ],
    },
    {
        "num": "5",
        "id": "sec-5",
        "title": "5. Exception-Handling, Emergency Hotfixes & Rollback Rules",
        "subsections": [
            {
                "id": "sec-5-1",
                "title": "5.1 Emergency Hotfix Fast-Track",
                "blocks": [
                    {
                        "type": "p",
                        "text": (
                            "When a critical production defect makes standard 8-business-day turnaround "
                            "unacceptable, teams may invoke the Emergency Hotfix fast-track subject to strict "
                            "eligibility and retroactive governance."
                        ),
                    },
                    {
                        "type": "bullets",
                        "items": [
                            "Strict Eligibility: Limited exclusively to (a) Severity-1 customer outages requiring immediate workaround steps, (b) active security CVE mitigation guidance, or (c) critical safety/regulatory misstatements capable of causing data loss, equipment damage, or compliance breach.",
                            "Minimum Pre-Publish Control: Requires at least two named individuals — the Author plus the Release Approver (or on-call Engineering Director) — confirming technical accuracy and zero credential leaks before pushing live. Target turnaround: <= 4 hours.",
                            "Mandatory Tagging: Tag the release ticket and commit message with [EMERGENCY-HOTFIX] and auto-generate a linked Retroactive QA ticket due within 48 hours.",
                            "Mandatory 48-Hour Retroactive Full Review: Within 48 hours of publication, the hotfix must complete full Gate 2 (Technical SME) and Gate 3 (Editorial & Compliance QA) reviews, appending the completed CHK-DOC-001 checklist to the Audit Packet.",
                        ],
                    },
                    {
                        "type": "callout",
                        "kind": "escalation",
                        "title": "ESCALATION RULE: 48-Hour Retroactive QA Breach",
                        "text": (
                            "If an Emergency Hotfix fails to complete retroactive Gate 2 and Gate 3 review "
                            "within 48 hours, an automated compliance alert escalates directly to the "
                            "Documentation Owner and VP of Engineering, and non-emergency releases from the "
                            "originating product team pause until closure."
                        ),
                    },
                ],
            },
            {
                "id": "sec-5-2",
                "title": "5.2 Formal Gate Waivers & Time-Bound Deviations",
                "blocks": [
                    {
                        "type": "p",
                        "text": (
                            "A Formal Waiver may temporarily defer a non-critical Gate 3 editorial defect "
                            "(for example, non-blocking screenshot refresh or minor formatting polish) to "
                            "protect a hard product launch date. Waivers are strictly prohibited for "
                            "unverified technical specs, broken safety warnings, legal/privacy gaps, or "
                            "exposed credentials."
                        ),
                    },
                    {
                        "type": "steps",
                        "items": [
                            "Log a Waiver Request inside the Gate 4 release ticket specifying the exact unmet checklist item, risk impact, and remediation ticket ID.",
                            "Obtain written sign-off from both the Release Approver and the Documentation Owner.",
                            "Set a mandatory remediation deadline no later than 14 calendar days post-release; unclosed waivers automatically escalate at Day 15.",
                        ],
                    },
                ],
            },
            {
                "id": "sec-5-3",
                "title": "5.3 Post-Release Defect Containment & Rollback Procedure",
                "blocks": [
                    {
                        "type": "p",
                        "text": (
                            "If a critical inaccuracy, broken build, or confidential data exposure is "
                            "discovered after Gate 5 publication, execute containment within 2 hours:"
                        ),
                    },
                    {
                        "type": "steps",
                        "items": [
                            "Alert the Release Approver and Documentation Owner immediately (and Security Incident Response within 15 minutes if credentials or PII are exposed).",
                            "Revert the production documentation portal to the last known-good Git tag or unpublish the defective PDF/DOCX distribution.",
                            "Log a Corrective and Preventive Action (CAPA) ticket identifying which gate failed to catch the defect.",
                            "Prepare and verify the corrected revision through the Emergency Hotfix path (Section 5.1) or standard Gates 1–5.",
                            "Notify impacted stakeholders once the corrected version is verified live.",
                        ],
                    },
                ],
            },
            {
                "id": "sec-5-4",
                "title": "5.4 SLA Breach Escalation Matrix",
                "blocks": [
                    {
                        "type": "table",
                        "caption": "Table 5: Review SLA Breach Escalation Path",
                        "headers": ["Escalation Level", "Trigger Condition", "Notification Target", "Required Action & Turnaround"],
                        "rows": [
                            ["Level 1 — Reminder", "Gate SLA reaches 75% elapsed without sign-off", "Assigned Reviewer & Author", "Confirm review ETA or reassign backup reviewer within 4 business hours."],
                            ["Level 2 — Manager", "Gate SLA exceeded by > 1 business day", "Engineering / QA Manager & Doc Owner", "Reassign qualified alternate SME/QA reviewer immediately; reprioritize queue."],
                            ["Level 3 — Executive", "Release-blocking SLA breach > 2 days or 48h Hotfix retro-QA missed", "VP of Engineering & Quality Compliance", "Convene same-day unblock review; log formal process deviation in quarterly audit."],
                        ],
                        "widths": [1.15, 1.85, 1.55, 1.95],
                    },
                ],
            },
        ],
    },
    {
        "num": "6",
        "id": "sec-6",
        "title": "6. Version Control, Archival & Periodic Review",
        "subsections": [
            {
                "id": "sec-6-1",
                "title": "6.1 Controlled Versioning & Lifecycle States",
                "blocks": [
                    {
                        "type": "table",
                        "caption": "Table 6: Document Lifecycle States and Versioning Rules",
                        "headers": ["Lifecycle State", "Version Format", "Access & Distribution Rule"],
                        "rows": [
                            ["Draft / In Review", "v0.1, v0.2 ... v(N).0-rc1", "Restricted to Git feature branches and staging previews; never linked from public portals."],
                            ["Effective (Current)", "v1.0, v1.1, v2.0", "Single authoritative version published on active portals and customer download centers."],
                            ["Superseded", "Prior vX.Y archived", "Moved to controlled version history archive with prominent banner pointing to current version."],
                            ["Obsolete / Withdrawn", "Prior vX.Y + OBSOLETE stamp", "Removed from active portals and search indexes; PDF watermarked OBSOLETE in archival storage."],
                        ],
                        "widths": [1.35, 1.55, 3.6],
                    },
                ],
            },
            {
                "id": "sec-6-2",
                "title": "6.2 Audit Retention & Annual Review Cycle",
                "blocks": [
                    {
                        "type": "bullets",
                        "items": [
                            "Immutable Retention: Retain all Gate 5 Audit Packets, signed checklists, and superseded controlled PDFs in access-controlled archival storage for a minimum of three (3) years (or longer where customer contracts or regulatory frameworks mandate).",
                            "Scheduled Annual Review: Every controlled document carries an automatic 12-month review reminder owned by the Documentation Owner. Even if zero changes are needed, the owner logs an Annual Review Confirmation updating the Next Review Date.",
                            "Out-of-Cycle Review Triggers: Mandatory review within 30 calendar days following a major product architecture shift, ISO/SOC 2 audit finding, security incident, or organizational ownership change.",
                        ],
                    },
                ],
            },
        ],
    },
    {
        "num": "7",
        "id": "sec-7",
        "title": "7. Governance Metrics & Audit Readiness",
        "subsections": [
            {
                "id": "sec-7-1",
                "title": "7.1 Quarterly Quality & Compliance KPIs",
                "blocks": [
                    {
                        "type": "p",
                        "text": (
                            "The Documentation Owner reports the five governance metrics in Table 7 during "
                            "quarterly Quality Management Reviews to detect review bottlenecks and verify "
                            "sustained audit readiness."
                        ),
                    },
                    {
                        "type": "table",
                        "caption": "Table 7: Quarterly Documentation Governance Metrics",
                        "headers": ["Metric", "Measurement Formula", "Target Threshold", "Audit Source"],
                        "rows": [
                            ["Gate SLA Adherence", "% of standard releases clearing G2–G4 within 6 business days", ">= 90%", "Jira / GitHub PR timestamps"],
                            ["First-Pass SME Approval", "% of PRs clearing Gate 2 with <= 1 rework cycle", ">= 80%", "PR review logs"],
                            ["Post-Release Link/Build Defects", "Count of Sev-1/Sev-2 broken links or clipped tables found live", "0 per quarter", "Gate 5 smoke logs & CAPA"],
                            ["Hotfix Retro-QA On-Time Rate", "% of Emergency Hotfixes closing full G2+G3 within 48 hours", "100%", "[EMERGENCY-HOTFIX] tickets"],
                            ["Annual Review Currency", "% of controlled docs reviewed within their 12-month window", "100%", "Document Control Register"],
                        ],
                        "widths": [1.55, 2.35, 1.05, 1.55],
                    },
                ],
            },
        ],
    },
    {
        "num": "8",
        "id": "sec-8",
        "title": "8. Revision History & Approval Sign-Off",
        "subsections": [
            {
                "id": "sec-8-1",
                "title": "8.1 Revision History",
                "blocks": [
                    {
                        "type": "table",
                        "caption": "Table 8: Controlled Document Revision History",
                        "headers": ["Version", "Effective Date", "Author", "Approver", "Summary of Changes"],
                        "rows": [
                            ["0.1", "2024-06-10", "A. Vardanyan", "Draft — Internal", "Initial SOP draft defining baseline peer review and publication workflow."],
                            ["0.9", "2024-07-08", "A. Vardanyan", "Engineering & QA Review", "Incorporated SME feedback, added Gate 0 intake classification and initial RACI draft."],
                            ["1.0", "2024-08-01", "A. Vardanyan", "VP of Engineering", "First controlled release establishing Gates 0–5 and annual review requirement."],
                            ["1.1", "2025-11-01", "A. Vardanyan", "VP of Engineering; Quality Lead", "Added Segregation of Duties mandate, SOC 2 CC8.1 audit packet hashes, and 14-day waiver expiry."],
                            ["2.0", "2026-12-13", "A. Vardanyan", "VP of Engineering; Director of Quality Compliance", "Major revision: added Emergency Hotfix 48h retro-QA escalation, 2-hour rollback SLA, 1-page SVG lifecycle flowchart (FIG-DOC-001), and companion CHK-DOC-001 checklist."],
                        ],
                        "widths": [0.6, 0.9, 1.0, 1.35, 2.65],
                    },
                ],
            },
            {
                "id": "sec-8-2",
                "title": "8.2 Controlled Approval Sign-Off",
                "blocks": [
                    {
                        "type": "table",
                        "caption": "Table 9: SOP-DOC-001 v2.0 Formal Approval Record",
                        "headers": ["Governance Role", "Title / Authority", "Approval Scope", "Effective Sign-Off Date"],
                        "rows": [
                            ["Author & Process Lead", "Senior Technical Writer", "Procedure design, flowchart & QA checklist", "2026-12-13"],
                            ["Document Owner", "Head of Technical Documentation", "Operational accountability & annual review ownership", "2026-12-13"],
                            ["Technical Approver", "VP of Engineering", "SME SLA commitment & CI/CD release gate enforcement", "2026-12-13"],
                            ["Compliance Approver", "Director of Quality Compliance", "ISO 9001 Clause 7.5 & SOC 2 CC8.1 audit alignment", "2026-12-13"],
                        ],
                        "widths": [1.35, 1.75, 2.35, 1.05],
                    },
                ],
            },
        ],
    },
]
