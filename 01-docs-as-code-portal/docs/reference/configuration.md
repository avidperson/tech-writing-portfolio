# Configuration & Paths Reference

Factual reference for Syncthing state directories, identity files, network port bindings, and primary `config.xml` configuration attributes.

!!! warning "Shut Down Syncthing Before Manual `config.xml` Edits"
    Syncthing holds its active configuration in memory and overwrites `config.xml` when settings change via the Web GUI or REST API. Stop the `syncthing` process before editing `config.xml` manually on disk, or apply live updates through `syncthing cli config`.

---

## 1. Default OS Directories

Run `syncthing paths` on any host to print the exact resolved paths for the active user and environment flags.

| Operating System | Default Configuration & State Directory (`v1.27+` / `v2.x`) | Legacy / Fallback Config Path |
| :--- | :--- | :--- |
| **Linux / Unix** | `$XDG_STATE_HOME/syncthing` (defaults to `~/.local/state/syncthing`) | `$XDG_CONFIG_HOME/syncthing` (`~/.config/syncthing`) if pre-existing |
| **macOS** | `~/Library/Application Support/Syncthing` | Same path for config and database |
| **Windows** | `%LOCALAPPDATA%\Syncthing` (`C:\Users\<User>\AppData\Local\Syncthing`) | Same path for config and database |

---

## 2. Core State, Cryptographic & Marker Files

| File / Directory | Location | Purpose |
| :--- | :--- | :--- |
| `config.xml` | Config directory | Primary XML configuration defining folders, remote devices, GUI bindings, and global network options. |
| `cert.pem` / `key.pem` | Config directory | X.509 certificate and private key authenticating BEP connections; `cert.pem` hashes directly to the node's **Device ID**. |
| `https-cert.pem` / `https-key.pem` | Config directory | Self-signed TLS certificate and private key protecting HTTPS connections to the Web GUI and REST API. |
| Index Database | State / data directory | Local metadata store tracking file version vectors, block `SHA-256` hashes, and peer delta indexes. |
| `.stfolder` | Root of each synced folder | Empty marker directory (or file) verified before every scan; if missing, Syncthing halts syncing that folder to prevent unmounted-drive data loss. |
| `.stignore` | Root of each synced folder | Local-only line-delimited ignore pattern file. Never transmitted to remote devices. |
| `.stversions/` | Root of each synced folder | Default archive directory storing displaced or deleted files when [file versioning](../how-to/file-versioning.md) is enabled. |

---

## 3. Network Ports & Firewall Requirements

| Port & Protocol | Direction | Default Binding | Service / Subsystem | Firewall Guidance |
| :--- | :--- | :--- | :--- | :--- |
| `8384/TCP` | Loopback only | `127.0.0.1:8384` | Web GUI & JSON REST API | Keep closed on external interfaces; administer remote servers via [SSH port forwarding](../how-to/remote-gui-ssh.md). |
| `22000/TCP` | Inbound & Outbound | `0.0.0.0:22000` (`tcp://0.0.0.0:22000`) | Block Exchange Protocol (`BEP`) over TCP | Allow on LAN/WAN firewalls for direct high-throughput peer transfers without relay throttling. |
| `22000/UDP` | Inbound & Outbound | `0.0.0.0:22000` (`quic://0.0.0.0:22000`) | Block Exchange Protocol (`BEP`) over `QUIC` | Allow alongside `22000/TCP` to enable UDP NAT hole punching when TCP port forwarding is unavailable. |
| `21027/UDP` | Local subnet | Broadcast / IPv6 multicast | Local LAN Discovery announcements | Allow on trusted LAN interfaces so local devices discover peers without internet access. |
| `443/TCP` | Outbound | Public Global Discovery pool | Global Discovery (`HTTPS`) | Allow outbound HTTPS if peers roam across dynamic WAN IP addresses. |
| `22067/TCP` | Outbound | Public or private Relay pool | `Relay v1` encrypted fallback sessions | Allow outbound (or disable `<relaysEnabled>false</relaysEnabled>` on air-gapped networks). |

---

## 4. `config.xml` Element & Attribute Reference

### `<folder>` Attributes & Child Elements

| Attribute / Element | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `id` | `string` | Required | Shared cluster identifier (`Folder ID`); must match identically on every peer sharing the folder. |
| `label` | `string` | `""` | Human-readable display name (`Folder Label`) shown in the local Web GUI; need not match across peers. |
| `path` | `path` | Required | Local filesystem directory path (supports `~` expansion for the user's home directory). |
| `type` | `enum` | `sendreceive` | Folder sync behavior: `sendreceive`, `sendonly`, `receiveonly`, or `receiveencrypted`. |
| `fsWatcherEnabled` | `bool` | `true` | Registers OS filesystem notifications (`inotify`, `FSEvents`, `ReadDirectoryChangesW`) for near-instant change detection. |
| `fsWatcherDelayS` | `int` | `10` | Seconds to batch rapid filesystem watcher events before hashing and announcing changes. |
| `rescanIntervalS` | `int` | `3600` | Full periodic disk rescan interval in seconds (`3600` when `fsWatcherEnabled="true"`, `60` when watcher is disabled; `0` disables periodic rescans). |
| `ignorePerms` | `bool` | `false` (`true` on Windows/FAT) | Ignores POSIX permission-bit changes (`chmod`), recommended on FAT/exFAT, SMB mounts, or cross-OS Android shares. |
| `markerName` | `string` | `.stfolder` | Safety marker filename or directory required at the folder root before scanning proceeds. |
| `<minDiskFree unit="%">` | `float` | `1` (`%`) | Pauses inbound block pulls if free disk space on the target volume drops below the specified `%`, `MB`, or `GB` threshold. |
| `<versioning type="...">` | `element` | Empty (disabled) | Configures archival strategy (`trashcan`, `simple`, `staggered`, or `external`) with nested `<param key="..." val="...">` elements. |

### `<device>`, `<gui>`, and `<options>` Key Settings

| Parent | Attribute / Child | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `<device>` | `id` | `string` | Required | 56-character Base32 **Device ID** of the peer node. |
| `<device>` | `compression` | `enum` | `metadata` | Wire compression policy: `metadata` (compresses index traffic only), `always`, or `never`. |
| `<device>` | `introducer` | `bool` | `false` | Automatically adds peers shared by this device across mutually shared folders. |
| `<device>` | `<address>` | `string` | `dynamic` | `dynamic` (uses local/global discovery) or explicit URI such as `tcp://192.168.1.50:22000`. |
| `<gui>` | `enabled` / `tls` | `bool` | `true` / `false` | Enables the Web GUI/REST server and enforces HTTPS transport (`tls="true"`). |
| `<gui>` | `<address>` | `host:port` | `127.0.0.1:8384` | TCP socket or Unix domain socket path serving the Web GUI and REST API. |
| `<gui>` | `<apikey>` | `string` | Auto-generated | Token required in the `X-API-Key` HTTP header for REST API calls and `syncthing cli`. |
| `<options>` | `<listenAddress>` | `string` | `default` | Expands `default` to `tcp://0.0.0.0:22000`, `quic://0.0.0.0:22000`, and dynamic relay listeners. |
| `<options>` | `<globalAnnounceEnabled>` | `bool` | `true` | Enables outbound announcements and lookups against public Global Discovery servers. |
| `<options>` | `<localAnnounceEnabled>` | `bool` | `true` | Enables local LAN discovery broadcasts on `21027/UDP`. |
| `<options>` | `<relaysEnabled>` | `bool` | `true` | Permits fallback connections through `Relay v1` servers when direct TCP/QUIC fails. |
| `<options>` | `<maxSendKbps>` / `<maxRecvKbps>` | `int` | `0` (unlimited) | Caps aggregate outbound or inbound BEP sync bandwidth in kilobytes per second (`KiB/s`). |

---

## 5. Canonical `config.xml` Excerpt

```xml
<configuration version="37">
    <folder id="quickstart-notes" label="Quickstart Notes" path="/srv/sync/notes"
            type="sendreceive" rescanIntervalS="3600" fsWatcherEnabled="true"
            fsWatcherDelayS="10" ignorePerms="false" autoNormalize="true">
        <filesystemType>basic</filesystemType>
        <device id="MFZWI3D-BONSGYC-YLTMRWG-C43ENR5-QXGZDMM-FZWI3DP-BONSGYY-LTMRWAD" introducedBy=""></device>
        <minDiskFree unit="%">1</minDiskFree>
        <versioning type="staggered">
            <param key="cleanInterval" val="3600"></param>
            <param key="maxAge" val="15552000"></param>
        </versioning>
        <paused>false</paused>
        <markerName>.stfolder</markerName>
    </folder>

    <gui enabled="true" tls="true" debugging="false">
        <address>127.0.0.1:8384</address>
        <user>opsadmin</user>
        <password>$2a$10$exampleBcryptHashStoredBySyncthingGenerate</password>
        <apikey>c9f4e2a1b8d74f6c9a2e1d0b3c5f7a9e</apikey>
        <theme>default</theme>
    </gui>

    <options>
        <listenAddress>default</listenAddress>
        <globalAnnounceEnabled>true</globalAnnounceEnabled>
        <localAnnounceEnabled>true</localAnnounceEnabled>
        <relaysEnabled>true</relaysEnabled>
        <natEnabled>true</natEnabled>
        <maxSendKbps>0</maxSendKbps>
        <maxRecvKbps>0</maxRecvKbps>
    </options>
</configuration>
```
