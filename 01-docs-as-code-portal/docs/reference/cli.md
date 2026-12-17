# CLI Commands & Flags Reference

Command-line specification for the `syncthing` binary, covering subcommands, runtime flags, environment variables, and process exit codes.

## Synopsis

```text
syncthing [serve] [--home=<dir> | --config=<dir> --data=<dir>] [serve flags]
syncthing generate [--home=<dir> | --config=<dir> --data=<dir>] [generate flags]
syncthing cli [--gui-address=<addr>] [--gui-apikey=<key>] <command> [subcommand...]
syncthing decrypt --to=<dir> [--password=<pw>] <encrypted-folder-path>
syncthing paths [--home=<dir> | --config=<dir> --data=<dir>]
syncthing device-id [--home=<dir> | --config=<dir>]
```

*(Invoking `syncthing` without a subcommand defaults to `syncthing serve`.)*

---

## 1. Subcommands Reference

| Subcommand | Operational Behavior | Example Invocation |
| :--- | :--- | :--- |
| `serve` | Starts the Syncthing synchronization engine, Web GUI/REST listener, and optional supervisor process (default subcommand). | `syncthing serve --no-browser` |
| `generate` | Creates `config.xml`, `cert.pem`, and `key.pem` in the target config directory (if missing) or updates Web GUI credentials offline without starting the sync engine. | `syncthing generate --gui-user=admin --gui-password=-` |
| `cli` | Connects to a running Syncthing instance over its REST API to inspect system status, query errors, or mutate `config.xml` live. | `syncthing cli show system` |
| `paths` | Prints all active resolved filesystem paths (`config.xml`, certificates, database, log files, audit logs, and default folder) and exits. | `syncthing paths` |
| `device-id` | Prints the local node's 56-character **Device ID** derived from `cert.pem` to `stdout` and exits. | `syncthing device-id` |
| `decrypt` | Verifies and decrypts an offline copy of a **Receive Encrypted** folder (`*.syncthing-enc`) into a destination directory using its encryption password. | `syncthing decrypt --to=/tmp/out /srv/enc-folder` |
| `upgrade` | Checks for or applies an upstream binary upgrade (`--check` checks only). Disabled in most Linux distribution packages built with `-no-upgrade`. | `syncthing upgrade --check` |

---

## 2. Command-Line Flags

### Shared Path Flags (`serve`, `generate`, `paths`, `device-id`, `cli`)

| Flag | Value Type | Constraints & Description |
| :--- | :--- | :--- |
| `--home=<dir>` | `path` | Sets a unified directory for both configuration files and the index database. Mutually exclusive with `--config` and `--data`. |
| `--config=<dir>` | `path` | Sets the directory holding `config.xml` and TLS certificates (`cert.pem`, `key.pem`). Cannot combine with `--home`. |
| `--data=<dir>` | `path` | Sets the directory holding the index database and state files. Cannot combine with `--home`. |

### `serve` Runtime Flags

| Flag | Value Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--no-browser` | `bool` | `false` | Suppresses launching the default desktop web browser on startup; standard for headless servers and `systemd` units. |
| `--no-restart` | `bool` | `false` | Runs the Syncthing engine directly without a monitor process; recommended when an external supervisor (`systemd`, `launchd`, Docker) handles restarts. |
| `--gui-address=<addr>` | `string` | From `config.xml` | Overrides the Web GUI/REST listen socket (`ip:port`, `http://...`, or `unix:///path/to.sock`). |
| `--gui-apikey=<key>` | `string` | From `config.xml` | Overrides the REST API key accepted in `X-API-Key` requests. |
| `--no-default-folder` | `bool` | `false` | Skips creating the default `~/Sync` folder if initializing a brand-new configuration on first start. |
| `--no-port-probing` | `bool` | `false` | Disables probing for free ports during initial config generation (uses fixed defaults `8384` and `22000`). |
| `--paused` / `--unpaused` | `bool` | Current config | Forces all configured remote devices and folders into a paused or unpaused state at startup. |
| `--logfile=<path>` | `path` | `default` (`stdout` or OS state dir) | Writes log entries to `<path>` (`-` forces `stdout`). |
| `--log-max-old-files=<n>` | `int` | `3` | Number of rotated log archives retained when `--logfile` rotation triggers. |
| `--audit` | `bool` | `false` | Writes detailed JSON event-stream audit records to a timestamped audit file in the state directory. |
| `--auditfile=<path>` | `path` | Timestamped file | Redirects `--audit` JSON output to a specific file path or `-` (`stdout`). |
| `--no-upgrade` | `bool` | Build-dependent | Disables automatic background binary upgrades for the current execution. |
| `--version` | `bool` | `false` | Prints the `syncthing` semantic version, Go runtime version, OS/architecture, and build tags, then exits. |

### `generate` & `decrypt` Specific Flags

| Subcommand | Flag | Value Type | Description |
| :--- | :--- | :--- | :--- |
| `generate` | `--gui-user=<user>` | `string` | Writes `<user>` into `<gui><user>` inside `config.xml`. |
| `generate` | `--gui-password=<pw>` | `string` | Hashes `<pw>` with `bcrypt` and updates `<gui><password>` in `config.xml`. Pass `-` to read the password from `stdin` without shell history exposure. |
| `generate` | `--no-default-folder` | `bool` | Generates `config.xml` and TLS keys with zero pre-configured `<folder>` entries. |
| `decrypt` | `--to=<dir>` | `path` | **Required.** Target directory where decrypted plaintext files are written. |
| `decrypt` | `--password=<pw>` | `string` | Folder encryption passphrase (if omitted, read from `FOLDER_PASSWORD` or interactive prompt). |
| `decrypt` | `--folder-id=<id>` | `string` | Explicit **Folder ID** used for key derivation if non-standard metadata is encountered. |
| `decrypt` | `--continue` | `bool` | Continues decrypting remaining files after logging corrupt or undecryptable individual blocks. |

---

## 3. Environment Variables

| Variable | Equivalent Flag / Effect | Example |
| :--- | :--- | :--- |
| `STHOMEDIR` | Equivalent to `--home=<dir>` (sets both config and data location). | `STHOMEDIR=/srv/st-profile` |
| `STCONFDIR` | Equivalent to `--config=<dir>` (sets configuration directory). | `STCONFDIR=/etc/syncthing` |
| `STDATADIR` | Equivalent to `--data=<dir>` (sets database/state directory). | `STDATADIR=/var/lib/syncthing` |
| `STGUIADDRESS` | Equivalent to `--gui-address=<addr>`. | `STGUIADDRESS=127.0.0.1:8390` |
| `STGUIAPIKEY` | Equivalent to `--gui-apikey=<key>`. | `STGUIAPIKEY=token123...` |
| `STNODEFAULTFOLDER` | When non-empty (`1`), skips creating the default `~/Sync` folder on initial config generation. | `STNODEFAULTFOLDER=1` |
| `STNOUPGRADE` | When non-empty (`1`), disables automatic self-upgrades. | `STNOUPGRADE=1` |

---

## 4. Process Exit Codes

Service supervisors (`systemd`, `supervisord`, container entrypoints) inspect these deterministic exit codes when `syncthing` terminates:

| Exit Code | Meaning | Supervisor / Operator Handling |
| :-: | :--- | :--- |
| `0` | Clean shutdown (`SIGINT` / `SIGTERM` / REST shutdown) | Do not treat as a crash; normal stop completed. |
| `1` | Runtime, flag, or configuration error | Inspect logs (`journalctl` or `--logfile`); verify path permissions and XML validity. |
| `2` | Upgrade not available | Returned by `syncthing upgrade --check` when already on the latest release. |
| `3` | Restart requested | When running with `--no-restart`, configure `RestartForceExitStatus=3 4` in `systemd` so the service manager restarts the binary cleanly. |
| `4` | Upgrade applied, restart required | Binary replaced on disk; `systemd` (`RestartForceExitStatus=3 4`) or monitor process relaunches the new binary. |
