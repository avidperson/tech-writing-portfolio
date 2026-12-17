# Documentation Plan: Syncthing Operations & Administration Portal

This plan defines the target reader personas, Diátaxis information architecture, content boundaries, and verification workflow for the nine-page Syncthing Docs-as-Code portal in `01-docs-as-code-portal/`.

---

## 1. Target User Personas

### Persona 1: Multi-Device Workstation & Homelab Operator

| Attribute | Profile Details |
| :--- | :--- |
| **Role & Technical Fluency** | Full-stack developer comfortable with terminal commands, local web interfaces, and standard file permissions, but new to decentralized peer-to-peer synchronization. |
| **Operating Environment** | macOS laptop, Windows 11 desktop, and a home NAS running Syncthing in a local LAN with occasional remote work over public Wi-Fi. |
| **Primary Goals** | Pair two machines quickly, keep active project folders and notes synchronized without third-party cloud storage, ignore heavy dependency directories (`node_modules/`, `.venv/`), and preserve historical file versions against accidental overwrites. |
| **Key Friction Points** | Unsure why **Folder ID** must match across machines when **Folder Label** differs; assumes `.stignore` automatically propagates to remote peers; worries an accidental deletion on one laptop will immediately erase files everywhere. |
| **Pages Consumed First** | `tutorials/quickstart.md`, `how-to/ignore-patterns.md`, `how-to/file-versioning.md`, `reference/troubleshooting.md` |

### Persona 2: Linux Infrastructure & Systems Engineer

| Attribute | Profile Details |
| :--- | :--- |
| **Role & Technical Fluency** | Systems administrator managing headless Ubuntu LTS servers, systemd service units, SSH bastion access, and firewall rulesets (`ufw`/`nftables`). |
| **Operating Environment** | Headless Linux file servers, off-site backup storage nodes, and untrusted remote cloud VMs separated by NAT and strict inbound firewall policies. |
| **Primary Goals** | Audit Syncthing's TLS cryptographic authentication and network port footprint (`22000/TCP`, `22000/UDP`, `21027/UDP`), administer headless Web GUIs over SSH port forwarding without exposing `0.0.0.0:8384`, enforce one-way (`sendonly`/`receiveonly`) or untrusted (`receiveencrypted`) backup topologies, and script maintenance via `syncthing` CLI subcommands. |
| **Key Friction Points** | Needs exact `config.xml` attributes, OS-specific state/config paths, deterministic CLI exit codes for service managers, and actionable diagnostics for `fs.inotify.max_user_watches` limits and missing `.stfolder` mount markers. |
| **Pages Consumed First** | `index.md`, `how-to/folder-types.md`, `how-to/remote-gui-ssh.md`, `reference/configuration.md`, `reference/cli.md`, `reference/troubleshooting.md` |

---

## 2. Diátaxis Site Map (9 Verified Pages)

The portal separates learning, task execution, conceptual understanding, and factual lookup across the four Diátaxis quadrants so procedural guides stay concise and reference tables remain scannable.

| # | Diátaxis Quadrant | Navigation Title | Source Path (`docs/`) | Primary Persona | Reader Job-to-be-Done | Upstream Verification Scope |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Explanation** | System Architecture Overview | `index.md` | Systems Engineer, Workstation Operator | Understand decentralized P2P topology, TLS Device IDs, discovery/relay roles, and block-level BEP sync lifecycle (with 2 original SVG diagrams). | BEP v1 spec, Discovery, Relaying, Security model |
| 2 | **Tutorials** | Quickstart: Pair & Sync Two Devices | `tutorials/quickstart.md` | Workstation Operator | Install/start Syncthing on two hosts, exchange **Device ID** strings, share a folder, and verify live bidirectional synchronization end to end. | Getting Started, Intro GUI, Adding Devices/Folders |
| 3 | **How-To Guides** | Exclude Files with `.stignore` | `how-to/ignore-patterns.md` | Workstation Operator, Systems Engineer | Exclude build artifacts and OS junk locally using wildcards, negation (`!`), case-insensitive `(?i)`, deletable `(?d)`, and `#include` files. | Ignoring Files (`.stignore` syntax & modifiers) |
| 4 | **How-To Guides** | Configure File Versioning | `how-to/file-versioning.md` | Workstation Operator, Systems Engineer | Protect shared folders against remote overwrites or deletions using Trash Can, Simple, Staggered, or External file versioning in `.stversions/`. | File Versioning strategies & parameters |
| 5 | **How-To Guides** | Enforce Folder Sync Modes | `how-to/folder-types.md` | Systems Engineer | Configure **Send Only**, **Receive Only**, and **Receive Encrypted** folder topologies and handle **Override Changes** / **Revert Local Changes** safely. | Folder Types & Untrusted (Encrypted) Devices |
| 6 | **How-To Guides** | Tunnel Remote GUI Over SSH | `how-to/remote-gui-ssh.md` | Systems Engineer | Access a headless server's `127.0.0.1:8384` Web GUI securely from a workstation via SSH local port forwarding (`ssh -L`) without opening firewall ports. | SSH Tunneling & GUI Listen Address security |
| 7 | **Reference** | Configuration & Paths Reference | `reference/configuration.md` | Systems Engineer | Look up OS default directories, state files (`config.xml`, `cert.pem`, `.stfolder`), network ports, and `<folder>`, `<device>`, `<gui>`, `<options>` XML attributes. | Syncthing Configuration (`config.xml`) & Firewall |
| 8 | **Reference** | CLI Commands & Flags Reference | `reference/cli.md` | Systems Engineer | Look up `syncthing` subcommands (`serve`, `generate`, `cli`, `paths`, `device-id`, `decrypt`), flags, environment variables, and process exit codes. | `syncthing(1)` Manpage & Environment Variables |
| 9 | **Reference** | Troubleshooting Matrix | `reference/troubleshooting.md` | Workstation Operator, Systems Engineer | Diagnose and resolve `folder marker missing`, `.sync-conflict-*` files, `inotify` watcher limits, `Out of Sync` states, and relay/NAT connectivity failures. | FAQ, Troubleshooting, `max_user_watches`, Conflicts |

---

## 3. Navigation Hierarchy & Quality Gates

```text
Syncthing Operations & Administration Portal
├── Overview & Architecture
│   └── System Architecture Overview (docs/index.md)
│       ├── Embedded SVG 1: assets/images/syncthing-architecture.svg
│       └── Embedded SVG 2: assets/images/syncthing-sync-flow.svg
├── Tutorials
│   └── Quickstart: Pair & Sync Two Devices (docs/tutorials/quickstart.md)
├── How-To Guides
│   ├── Exclude Files with .stignore (docs/how-to/ignore-patterns.md)
│   ├── Configure File Versioning (docs/how-to/file-versioning.md)
│   ├── Enforce Folder Sync Modes (docs/how-to/folder-types.md)
│   └── Tunnel Remote GUI Over SSH (docs/how-to/remote-gui-ssh.md)
└── Reference
    ├── Configuration & Paths Reference (docs/reference/configuration.md)
    ├── CLI Commands & Flags Reference (docs/reference/cli.md)
    └── Troubleshooting Matrix (docs/reference/troubleshooting.md)
```

### Automated Verification Pipeline

1. **Strict Build Check:** `mkdocs build --strict` fails on any unresolved internal Markdown link, missing asset, unrecognized nav target, or Markdown extension error.
2. **HTML Link, Anchor & Asset Audit:** `python scripts/check_links.py` parses all compiled HTML pages under `site/`, verifying every relative link, `#fragment` target ID, and embedded SVG diagram.
3. **Continuous Deployment:** `.github/workflows/deploy.yml` executes both checks on every push and pull request targeting `main` before publishing the artifact to GitHub Pages.
