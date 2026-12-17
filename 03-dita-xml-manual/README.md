# Single-Sourced DITA XML Mini-Manual: Raspberry Pi Headless Server

## Case Study

### Project Goal & Audience
Build a single-sourced OASIS DITA 1.3 technical manual for Linux system administrators and homelab operators provisioning headless Raspberry Pi 4 and 5 servers, demonstrating strict structured authoring, topic reuse, and multi-channel publishing from one XML source tree.

### Scope & Ownership
Authored nine strict DITA 1.3 topics (three Concept, four Task, two Reference), a root `manual.ditamap` with a cross-topic `<reltable>`, a key-definitions map (`keys.ditamap`) for `keyref` variables, a centralized safety warnings warehouse (`reuse/warnings-warehouse.dita`) consumed via `conref`, custom HTML5 styling, and automated build/QA scripts.

### Tools & Workflow
Hand-authored OASIS DITA 1.3 XML, official DITA Open Toolkit (`dita-ot 4.4.2`) running on Java `25.0.2 LTS` in `--processing-mode=strict` for DTD validation, styled HTML5 generation, Apache FOP bookmarked PDF publishing, and Python verification scripts.

### Key Editorial Decisions
Enforced strict Concept/Task/Reference separation; centralized recurring lockout, firewall, overwrite, and power-loss warnings in a warehouse topic; isolated Bookworm paths (`/boot/firmware/config.txt`, `sshd_config.d/`) via `keyref` variables; and verified all commands against Debian 12 / Raspberry Pi OS Lite.

### Deliverable Links
[Compiled HTML5 Portal](./out/html5/index.html) · [Bookmarked PDF Manual](./out/pdf/manual.pdf) · [Root Ditamap](./manual.ditamap) · [Key Definitions](./keys.ditamap) · [Warnings Warehouse](./reuse/warnings-warehouse.dita)

---

## Single-Source DITA Source Tree

```text
03-dita-xml-manual/
├── manual.ditamap                              # Root DITA 1.3 map with <topichead> groups & <reltable>
├── keys.ditamap                                # Resource-only <keydef> map (product, OS, imager, ports)
├── reuse/
│   └── warnings-warehouse.dita                 # 4 centralized danger/warning/caution <note> blocks (conref)
├── topics/
│   ├── concepts/
│   │   ├── c-headless-architecture.dita        # Concept 1: First-boot headless architecture
│   │   ├── c-ssh-key-authentication.dita       # Concept 2: Ed25519 SSH key authentication model
│   │   └── c-storage-and-power.dita            # Concept 3: Power supply & microSD wear reliability
│   ├── tasks/
│   │   ├── t-flash-os-lite.dita                # Task 1: Flash Raspberry Pi OS Lite via Imager
│   │   ├── t-first-boot-ssh.dita               # Task 2: Discover server & complete first SSH login
│   │   ├── t-harden-ssh-firewall.dita          # Task 3: Harden OpenSSH drop-in & enable UFW
│   │   └── t-configure-auto-updates.dita       # Task 4: Enable unattended-upgrades & verify NTP sync
│   └── reference/
│       ├── r-admin-commands.dita               # Reference 1: Headless administration CLI table
│       └── r-ports-and-paths.dita              # Reference 2: Network ports, systemd units & paths
├── styles/
│   └── manual.css                              # Custom HTML5 stylesheet copied by DITA-OT
├── out/
│   ├── html5/                                  # Compiled multi-page HTML5 manual (DITA-OT 4.4.2)
│   └── pdf/
│       └── manual.pdf                          # Compiled bookmarked PDF (DITA-OT 4.4.2 + Apache FOP)
├── scripts/
│   ├── build_dita.py                           # Strict DITA-OT validation + HTML5 & PDF build script
│   └── verify_dita_manual.py                   # Automated XML, reuse, HTML5 link & PDF bookmark verifier
└── README.md                                   # Project overview and case study summary
```

---

## Reuse & Architecture Highlights

| DITA Feature | Implementation File(s) | Operational Benefit |
| :--- | :--- | :--- |
| **`keyref` Variable Substitution** | [`keys.ditamap`](./keys.ditamap) (`product-name`, `os-name`, `imager-name`, `imager-version`, `ssh-port`, `ssh-key-type`, `manual-version`) | Updates hardware generations, OS codenames, or versions across all 9 topics and both outputs from a single file. |
| **`conref` Safety Warehouse** | [`reuse/warnings-warehouse.dita`](./reuse/warnings-warehouse.dita) (`warn-sd-overwrite`, `warn-ssh-lockout`, `warn-ufw-allow-ssh-first`, `warn-power-loss`) | Guarantees identical wording for high-risk warnings across Concept and Task topics without copy-paste drift. |
| **Relationship Table (`<reltable>`)** | [`manual.ditamap`](./manual.ditamap) | Auto-generates **Related concepts**, **Related tasks**, and **Related reference** links in HTML5 and page-numbered cross-links in PDF. |

---

## Local Build & Verification

Run from inside `03-dita-xml-manual/` (requires Java 17+ and DITA-OT `4.x` in `.tools/dita-ot-4.4.2/` or `PATH`):

```powershell
# Run strict OASIS DITA 1.3 DTD validation and rebuild both out/html5/ and out/pdf/manual.pdf
python scripts/build_dita.py

# Preview the compiled HTML5 output locally (open http://127.0.0.1:8000/out/html5/index.html)
python -m http.server 8000

# Run automated verification (XML, conref/keyref resolution, HTML5 links, PDF bookmarks, editorial)
python scripts/verify_dita_manual.py
```
