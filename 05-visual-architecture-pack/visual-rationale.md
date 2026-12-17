# Visual Architecture Rationale: Why Each Diagram Replaces Prose

Technical diagrams earn their space only when spatial layout, directional flow, or branching structure conveys relationships faster and with less ambiguity than linear paragraphs. This rationale documents the design system and communication trade-offs behind the three original vector diagrams in `05-visual-architecture-pack/`.

---

## 1. Unified Visual System & Accessibility Constraints

All three SVGs (`diagrams/svg/01–03*.svg`) and the print-ready 2-page Quick-Start Reference Card share one strict visual grammar:

| Design Token | Hex Value | Semantic Meaning Across All 3 Diagrams |
| :--- | :---: | :--- |
| **Architecture Navy** | `#0C4A6E` | Core peer nodes, local engine steps, and document headers |
| **Encrypted Data Teal** | `#0F766E` | Authenticated BEP `TLS 1.3` transfers (`22000/TCP\|UDP`) and verified healthy end states |
| **Discovery / OS Indigo** | `#4338CA` | Control-plane address lookups (`21027/UDP`, `443/TCP`) and OS watcher/ACL remediation |
| **Caution / Fallback Amber** | `#B45309` | Relay v1 NAT fallback (`22067/TCP`) and non-destructive `.sync-conflict-*` branches |
| **Destructive Alert Crimson** | `#B91C1C` | Data-loss hazard guards (unmounted `.stfolder`, **Override Changes**, **Revert Local Changes**) |

- **Non-Color Encoding (WCAG 1.4.1):** Every plane uses distinct stroke patterns (solid for BEP data, short-dash for Discovery, long-dash for Relay) paired with circular **numbered callout badges (`1`–`6`)** and inline text labels so monochrome laser prints and color-vision-deficient readers lose zero meaning.
- **Diagrams-as-Code Maintainability:** Hand-authored clean SVG markup (`viewBox="0 0 1000 580"` / `560`) tracks line-by-line in Git diffs, scales losslessly into print PDFs, and embeds semantic `<title>` and `<desc>` elements for screen-reader parity.

---

## 2. Diagram-by-Diagram Prose Replacement Analysis

### (a) System Architecture Overview (`01-system-architecture.svg`)

- **Prose Problem Replaced:** Explaining Syncthing's decentralized trust model in prose requires ~400 words across three separate sections (ports, TLS authentication, and privacy guarantees) just to answer one security reviewer question: *"Can a Discovery or Relay server read my files?"*
- **Why the Visual Wins:** Spatial separation immediately isolates the **Discovery Plane** (`[3]`) and **Relay Fallback Plane** (`[4]`) above the two peer nodes while routing the solid **Direct BEP Data Tunnel** (`[2]`) directly between `cert.pem` endpoints (`[1]`). Security architects immediately see that TLS terminates inside Peer A and Peer B, that Web GUI ports stay confined to `127.0.0.1:8384` / SSH tunnels (`[5]`), and that `.stfolder`/`.stignore` guards (`[6]`) remain local to each disk.

### (b) File Sync & Discovery Pipeline (`02-sync-discovery-pipeline.svg`)

- **Prose Problem Replaced:** Prose descriptions of Syncthing routinely conflate one-time peer discovery with continuous block synchronization, leaving developers unsure whether `IndexUpdate` messages transmit raw file bytes or when `.stversions/` archiving runs relative to disk replacement.
- **Why the Visual Wins:** Splitting the diagram into **Phase A (Discovery & Transport Selection)** (`[1]`–`[2]`) feeding vertically into **Phase B (Five-Stage Block Synchronization)** (`[3]`–`[6]`) makes the exact temporal sequence unmistakable: `.stfolder` and `.stignore` filtering (`[3]`) runs *before* `SHA-256` hashing; metadata-only `IndexUpdate` packets (`[4]`) precede selective missing-block pulls (`[5]`); and `.stversions/` archiving occurs inside the final atomic `.syncthing.*.tmp` swap (`[6]`).

### (c) Sync Conflict Troubleshooting Decision Tree (`03-conflict-decision-tree.svg`)

- **Prose Problem Replaced:** Under active sync failures, operators scanning long FAQ paragraphs frequently skip safety warnings—recreating `.stfolder` inside an empty unmounted mountpoint (which broadcasts mass deletions to all peers) or clicking **Override Changes** / **Revert Local Changes** before backing up local edits.
- **Why the Visual Wins:** A four-branch decision spine starting from Web GUI folder alerts (`[1]`) forces the operator down the exact diagnostic path (`[2]` mount verification before `mkdir .stfolder`, `[3]` non-destructive `diff` before deleting `*.sync-conflict-*`, `[4]`–`[5]` explicit crimson warning before destructive mode buttons, and `[6]` `fs.inotify.max_user_watches=204800` / `ignorePerms="true"`). Decision-tree branching cuts mean-time-to-remediation while visually gating irreversible steps.
