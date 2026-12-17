# Syncthing Customer-Facing Changelog (`v2.1.6` – `v2.2.0`)

This consolidated changelog compiles three consecutive stable Syncthing releases fetched directly from the [`syncthing/syncthing`](https://github.com/syncthing/syncthing) GitHub repository (`v2.1.6`, `v2.1.7`, and `v2.2.0`). Each edition transforms raw engineering commits and pull request titles into scannable, user-impact documentation grouped into four consistent sections: **New Features**, **Improvements**, **Bug Fixes**, and **Breaking Changes & Migration Notes**.

| Version | Release Date | Release Type | Upgrade Priority | Standalone Edition |
| :--- | :--- | :--- | :--- | :--- |
| **`v2.2.0`** | 2026-12-08 | Minor Feature & Security | **High (Security Fix)** | [releases/v2.2.0.md](./v2.2.0.md) |
| **`v2.1.7`** | 2026-10-21 | Stability & Protocol Hardening | Standard | [releases/v2.1.7.md](./v2.1.7.md) |
| **`v2.1.6`** | 2026-10-06 | Maintenance & Accessibility | Standard | [releases/v2.1.6.md](./v2.1.6.md) |

---

## v2.2.0 — December 8, 2026

- **GitHub Tag:** [`v2.2.0`](https://github.com/syncthing/syncthing/releases/tag/v2.2.0) · **Compare:** [`v2.1.7...v2.2.0`](https://github.com/syncthing/syncthing/compare/v2.1.7...v2.2.0) (24 commits)
- **Security Advisory — Upgrade Recommended:** Fixes a cross-folder isolation bug (`604b5e16`) where a trusted peer could craft requests to receive block data recently sent to another peer and folder. Upgrade all multi-peer nodes promptly.

### New Features

- **Storage size caps for Trash Can and Simple file versioning:** Added a `maxSize` option to **Trash Can** and **Simple** file versioning ([PR #10930](https://github.com/syncthing/syncthing/pull/10930), fixes `#9581`). After time-based cleanup runs, Syncthing removes the oldest archived files first until `.stversions/` fits within the configured size cap.
- **One-click magic token login from `syncthing browse` and `syncthing serve`:** Added short-lived magic tokens when opening the local Web GUI from the CLI ([PR #10810](https://github.com/syncthing/syncthing/pull/10810)), letting desktop users keep GUI authentication enabled without re-typing passwords on every launch.

### Improvements

- **Simplified peer discovery cache architecture:** Refactored discovery address caching into `cachedFinder` to reduce cache state complexity ([PR #10956](https://github.com/syncthing/syncthing/pull/10956)).
- **Removed empty Web GUI translation files:** Dropped empty `az` and `ckb` locale files from the Web GUI bundle ([PR #10959](https://github.com/syncthing/syncthing/pull/10959)).
- **Build, dependency, and cloud SDK maintenance:** Updated Go module dependencies, pinned GitHub Actions commit hashes (`actions/setup-go` `7.1.0`), and migrated internal AWS SDK usage to `aws-sdk-v2` ([PR #10962](https://github.com/syncthing/syncthing/pull/10962), [PR #10963](https://github.com/syncthing/syncthing/pull/10963), [PR #10964](https://github.com/syncthing/syncthing/pull/10964), [PR #10973](https://github.com/syncthing/syncthing/pull/10973), [PR #10974](https://github.com/syncthing/syncthing/pull/10974), `ce84f4f3`).

### Bug Fixes

- **Security fix — enforced folder separation on protocol request buffers:** Cleared and truncated request buffers between peer requests to prevent cross-folder block leakage (commit `604b5e16`).
- **Excluded invalid remote files from availability reporting:** Stopped reporting invalid files on remote devices as available for download ([PR #10944](https://github.com/syncthing/syncthing/pull/10944), fixes `#10943`).
- **Skipped ignored folders during auto-accept:** Prevented previously ignored folder invitations from being inadvertently auto-accepted (fixes `#10935`, commit `a4a2da47`).

### Breaking Changes & Migration Notes

- **No breaking configuration or database schema changes.** Upgrades from `v2.1.x` require no manual migration.
- **Priority Security Upgrade:** Pull `docker.io/syncthing/syncthing:2.2.0` / `ghcr.io/syncthing/syncthing:2.2.0`, upgrade via `https://apt.syncthing.net/`, or install binaries from [GitHub Releases](https://github.com/syncthing/syncthing/releases/tag/v2.2.0).

---

## v2.1.7 — October 21, 2026

- **GitHub Tag:** [`v2.1.7`](https://github.com/syncthing/syncthing/releases/tag/v2.1.7) · **Compare:** [`v2.1.6...v2.1.7`](https://github.com/syncthing/syncthing/compare/v2.1.6...v2.1.7) (14 commits) · **Toolchain:** Go `1.27.3`

### New Features

- No new end-user features; this maintenance release focuses on protocol validation, SQLite stability, and Receive-Only/Receive-Encrypted accuracy.

### Improvements

- **Strict incoming BEP message validation:** Added `protovalidate` unmarshal-time validation enforcing positive block offsets and bounded field limits on incoming peer messages ([PR #10838](https://github.com/syncthing/syncthing/pull/10838)).
- **Reduced global discovery chatter and honored `Retry-After`:** Skipped identical global discovery announcements and obeyed HTTP `Retry-After` rate-limit headers ([PR #10918](https://github.com/syncthing/syncthing/pull/10918)).
- **Request body size caps on public services:** Added upper body-size caps for incoming requests to public Syncthing services (commit `2d2ffc16`).
- **Toolchain & dependency refresh:** Built with Go `1.27.3` and updated third-party Go dependencies ([PR #10917](https://github.com/syncthing/syncthing/pull/10917)).

### Bug Fixes

- **Fixed Receive-Only block reconciliation:** Corrected block comparisons when reconciling **Receive Only** folders to prevent false local modification flags ([PR #10929](https://github.com/syncthing/syncthing/pull/10929), fixes `#10928`).
- **Verified local edits before metadata shortcuts:** Checked for local changes prior to applying metadata-only sync shortcuts ([PR #10925](https://github.com/syncthing/syncthing/pull/10925), fixes `#10924`).
- **Fixed parent directory ownership copying:** Ensured parent ownership copies reliably when `copyOwnershipFromParent` is enabled ([PR #10926](https://github.com/syncthing/syncthing/pull/10926), fixes `#8399`).
- **Prevented premature SQLite GC of deleted Receive-Encrypted files:** Fixed early garbage collection of deleted file records in **Receive Encrypted** folders ([PR #10916](https://github.com/syncthing/syncthing/pull/10916)).
- **Bounded SQLite prepared statements:** Prevented unbounded prepared-statement accumulation in SQLite queries ([PR #10915](https://github.com/syncthing/syncthing/pull/10915)).
- **Converted malformed protocol panics to clean errors:** Handled malformed peer payloads as protocol errors rather than panics ([PR #10923](https://github.com/syncthing/syncthing/pull/10923)).
- **Handled missing max-sequence file entries safely:** Added defensive handling for missing max-sequence entries during database lookups ([PR #10912](https://github.com/syncthing/syncthing/pull/10912)).

### Breaking Changes & Migration Notes

- **No breaking configuration or database schema changes.**
- **Protocol Hardening Compatibility:** Strict `protovalidate` validation ([PR #10838](https://github.com/syncthing/syncthing/pull/10838)) rejects non-compliant third-party BEP clients that send negative offsets or out-of-bounds message fields. Official Syncthing peers are unaffected.

---

## v2.1.6 — October 6, 2026

- **GitHub Tag:** [`v2.1.6`](https://github.com/syncthing/syncthing/releases/tag/v2.1.6) · **Compare:** [`v2.1.5...v2.1.6`](https://github.com/syncthing/syncthing/compare/v2.1.5...v2.1.6) (13 commits)

### New Features

- No new end-user features; maintains the `v2.1` feature set (`group` organization, HTTP/HTTPS `CONNECT` proxies, configurable `blockIndexing`, and `sessionCookieDurationS` / `sessionCookiePath`).

### Improvements

- **Faster index transmission:** Removed an unnecessary wait during peer index transmission ([PR #10908](https://github.com/syncthing/syncthing/pull/10908)).
- **Improved Web GUI contrast & accessibility:** Enhanced header/button color contrast ([PR #10815](https://github.com/syncthing/syncthing/pull/10815)) and added screen reader ARIA labels to buttons in the **Edit Device** modal ([PR #10874](https://github.com/syncthing/syncthing/pull/10874)).
- **Cleaner outgoing HTTP/2 client handling:** Adopted a shared short-lived HTTP client with HTTP/2 support and disabled unnecessary outgoing HTTP keepalive connections ([PR #10901](https://github.com/syncthing/syncthing/pull/10901), [PR #10891](https://github.com/syncthing/syncthing/pull/10891)).

### Bug Fixes

- **Restored Windows detached-console log files:** Kept writing to `--log-file` targets even when `stdout` is unavailable on detached Windows 24H2 consoles ([PR #10889](https://github.com/syncthing/syncthing/pull/10889), fixes `#10882`).
- **Blocked introducers from self-attaching to unshared folders:** Prevented **Introducer** devices from adding themselves to folders not already shared with them ([PR #10880](https://github.com/syncthing/syncthing/pull/10880)).
- **Explicit temp-file creation error reporting:** Returned folder errors immediately when temporary sync files cannot be created ([PR #10883](https://github.com/syncthing/syncthing/pull/10883)).
- **Fixed file watcher duration conversion:** Corrected floating-point duration conversion in the watch aggregator ([PR #10900](https://github.com/syncthing/syncthing/pull/10900), fixes `#10899`).

### Breaking Changes & Migration Notes

- **No breaking configuration or database schema changes.**
- **Introducer Boundary Enforcement:** Introducers can no longer add themselves to unshared folders ([PR #10880](https://github.com/syncthing/syncthing/pull/10880)); share additional folders explicitly via **Edit Folder** > **Sharing**.
