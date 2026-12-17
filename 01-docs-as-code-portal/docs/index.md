# System Architecture Overview

Syncthing is an open-source, continuous peer-to-peer file synchronization engine that synchronizes directories across devices without storing file contents on a central cloud server. Every participating host runs the same `syncthing` binary, authenticates peers cryptographically using TLS certificates, and exchanges changed file blocks directly over the **Block Exchange Protocol (BEP)**.

---

## Portal Navigation by Diátaxis Task Type

Use this map to jump directly to step-by-step setup, operational tasks, or technical specifications:

| Section | Topic | Purpose |
| :--- | :--- | :--- |
| **Tutorials** | [Quickstart: Pair & Sync Two Devices](tutorials/quickstart.md) | Launch two Syncthing nodes, verify **Device ID** strings, and synchronize your first shared folder. |
| **How-To Guides** | [Exclude Files with `.stignore`](how-to/ignore-patterns.md) | Filter build caches, temporary files, and OS metadata locally per device. |
| **How-To Guides** | [Configure File Versioning](how-to/file-versioning.md) | Retain overwritten or deleted files inside `.stversions/` using Trash Can, Simple, Staggered, or External strategies. |
| **How-To Guides** | [Enforce Folder Sync Modes](how-to/folder-types.md) | Configure **Send Only**, **Receive Only**, and **Receive Encrypted** replication topologies. |
| **How-To Guides** | [Tunnel Remote GUI Over SSH](how-to/remote-gui-ssh.md) | Administer a headless server's `127.0.0.1:8384` Web GUI securely over `ssh -L`. |
| **Reference** | [Configuration & Paths Reference](reference/configuration.md) | Look up OS default directories, network ports, and `config.xml` elements. |
| **Reference** | [CLI Commands & Flags Reference](reference/cli.md) | Look up `syncthing` subcommands, runtime flags, environment variables, and exit codes. |
| **Reference** | [Troubleshooting Matrix](reference/troubleshooting.md) | Resolve missing `.stfolder` markers, `.sync-conflict-*` files, `inotify` limits, and NAT issues. |

---

## 1. Decentralized Topology & Network Planes

Syncthing separates address discovery, encrypted peer data transfer, and NAT relay fallback into distinct network planes. No external discovery or relay server ever holds the cryptographic keys required to read synchronized file names or contents.

<div class="diagram-frame">
  <img src="assets/images/syncthing-architecture.svg" alt="Syncthing decentralized peer-to-peer system architecture showing Peer A and Peer B connected via a TLS 1.3 BEP tunnel on port 22000, with separate Local/Global Discovery lookup and Relay v1 fallback planes.">
  <p class="diagram-caption">Figure 1: Syncthing separates direct BEP data synchronization (port 22000) from discovery coordinate lookup and end-to-end encrypted relay fallback.</p>
</div>

### Core Architectural Components

| Component | Network Binding / Path | Architectural Responsibility |
| :--- | :--- | :--- |
| **Cryptographic Identity (`cert.pem`, `key.pem`)** | OS config directory | Generates an X.509 TLS certificate on first run (`syncthing generate`). The **Device ID** is a Base32-encoded `SHA-256` hash of `cert.pem` with Luhn check digits grouped for readability. |
| **Block Exchange Protocol (`BEP v1`)** | `22000/TCP` & `22000/UDP` (`QUIC`) | Multiplexes cluster configuration handshakes (`ClusterConfig`), delta file indexes (`Index` / `IndexUpdate`), and raw block requests (`Request` / `Response`) over a mutually authenticated TLS 1.3 session. |
| **Local Discovery** | `21027/UDP` (IPv4 broadcast / IPv6 multicast) | Announces a device's **Device ID** and LAN listening sockets on the local subnet so peers on the same network connect directly without internet access. |
| **Global Discovery** | Outbound `HTTPS` (`443/TCP`) | Registers a mapping from **Device ID** to external `IP:Port` coordinates. Acts strictly as a directory service and receives zero folder names, file metadata, or data blocks. |
| **Relay Fallback (`Relay v1`)** | Outbound `22067/TCP` | Forwards raw TLS byte streams between two peers when strict symmetric NATs or firewalls block direct TCP and QUIC hole punching. Because TLS terminates inside the peer nodes, the relay cannot inspect or tamper with traffic. |
| **Web GUI & Local REST API** | `127.0.0.1:8384/TCP` (default) | Serves the built-in browser administration UI and JSON REST endpoints. Binds strictly to loopback by default so external hosts on the network cannot reach the management plane unless explicitly reconfigured or tunneled. |

---

## 2. Block Synchronization Lifecycle

Rather than copying entire files whenever bytes change, Syncthing divides files into content-addressed blocks ranging from `128 KiB` to `16 MiB` (scaled automatically by total file size) and tracks changes through per-file version vectors in its local index database.

<div class="diagram-frame">
  <img src="assets/images/syncthing-sync-flow.svg" alt="Five-stage Block Exchange Protocol synchronization flow: Detect and Filter, Chunk and Hash, Index Update over TLS, Diff and Block Pull, and Atomic Swap on the receiving peer, plus non-destructive sync-conflict handling.">
  <p class="diagram-caption">Figure 2: Five-stage BEP synchronization lifecycle showing delta block reuse, atomic temporary-file replacement, and concurrent conflict preservation.</p>
</div>

### Five-Stage Update Sequence

1. **Filesystem Detection & Filtering:** Each shared folder maintains an OS filesystem watcher (`inotify` on Linux, `FSEvents` on macOS, `ReadDirectoryChangesW` on Windows) paired with a periodic safety rescan (`rescanIntervalS`, defaulting to `3600` seconds when watching is active). Before scanning, Syncthing verifies that the folder's `.stfolder` safety marker exists on disk—preventing an unmounted volume from appearing as a mass deletion—and skips any path matched by the local `.stignore` file.
2. **Block Chunking & `SHA-256` Hashing:** Modified files are sliced into fixed-size blocks (`128 KiB` for small files up to `16 MiB` for multi-gigabyte files). Syncthing computes a `SHA-256` digest for every block and increments the file's logical version counter for the local device in its index database.
3. **Delta Index Announcement:** Connected peers sharing the same **Folder ID** immediately receive a compact `IndexUpdate` message over `22000/TCP` or `22000/UDP`. The message carries file paths, permissions, modification timestamps, version vectors, and ordered `SHA-256` block lists—never raw file bytes.
4. **Local Block Reuse & Missing-Block Pull:** The receiving node merges incoming metadata into its global model and diffs the target `SHA-256` list against blocks already present on its local disk (including unchanged blocks in the previous file revision or identical blocks in renamed files). It issues `Request` packets over BEP only for missing block digests, optionally pulling blocks across multiple connected peers in parallel.
5. **Staging, Verification & Atomic Replacement:** Incoming bytes write to a hidden temporary file (`.syncthing.<filename>.tmp` on Unix/macOS or `~syncthing~<filename>.tmp` on Windows). Once every block passes `SHA-256` verification, Syncthing archives the displaced file into `.stversions/` (when [file versioning](how-to/file-versioning.md) is configured) and atomically renames the temporary file over the target path.

---

## 3. Trust Model & Concurrent Conflict Handling

- **Explicit Mutual Trust:** Two devices synchronize a folder only after **Device A** explicitly adds **Device B**'s **Device ID**, **Device B** accepts or adds **Device A**, and both devices enable sharing for an identical **Folder ID**. Possession of a **Device ID** alone grants zero access until both administrators approve the pairing.
- **Untrusted Storage Peers:** When backing up sensitive data to an untrusted remote server, configuring the remote peer with an encryption password and setting its folder mode to **Receive Encrypted** encrypts file names, metadata, and block payloads locally with `AES-GCM` / `XChaCha20-Poly1305` derivatives before transmission. See [Enforce Folder Sync Modes](how-to/folder-types.md).
- **Non-Destructive Conflict Resolution:** Because Syncthing operates without distributed file locks, two offline peers can edit the same file concurrently. When they reconnect and detect diverging version vectors, Syncthing deterministically promotes one file (preferring the newest modification timestamp) and renames the competing revision to `<filename>.sync-conflict-<YYYYMMDD>-<HHMMSS>-<modifiedBy>.<ext>` so zero user edits are lost.
