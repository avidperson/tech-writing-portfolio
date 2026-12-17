# Troubleshooting Matrix

Use this diagnostic matrix to match exact Web GUI error banners, log strings, and stalled folder statuses to their root cause, verification command, and corrective action.

---

## 1. Quick Diagnostic Matrix

| Symptom / Exact Error String | Subsystem | Root Cause | Diagnostic Check | Verified Resolution |
| :--- | :--- | :--- | :--- | :--- |
| `folder marker missing` or `folder path missing` | Storage / Mounts | The `.stfolder` marker inside the shared folder disappeared, or an external disk / SMB / NFS volume unmounted. Syncthing halts to prevent wiping remote peers. | Verify mount status (`mount`, `df -h`, or Windows Drive Explorer) and check `ls -la <folder-path>/.stfolder`. | Remount the storage volume first. Only if the volume is mounted and files are intact, recreate the marker (`mkdir <folder-path>/.stfolder`) and select **Rescan**. |
| `failed to setup inotify handler: no space left on device` | Linux `fsWatcher` | Directory count across watched folders exceeds the Linux kernel `fs.inotify.max_user_watches` limit (despite misleading OS error text). | Run `cat /proc/sys/fs/inotify/max_user_watches` and check free disk space with `df -h`. | Raise `fs.inotify.max_user_watches=204800` via `/etc/sysctl.d/90-syncthing.conf` and apply with `sudo sysctl --system` (see recipe below). |
| `<name>.sync-conflict-<date>-<time>-<ID>.<ext>` files appear | Version Vectors | Two peers modified the same file offline or before index updates converged. Syncthing kept both revisions to prevent silent data loss. | Compare both files with `diff -u` or your editor's diff view; check which `<ID>` generated the conflict suffix. | Merge needed edits into `<name>.<ext>`, delete the `.sync-conflict-*` copy, and allow the deletion to synchronize across peers. |
| Folder stuck on `Out of Sync` with **Failed Items** list | OS Permissions / File Locks | Operating system denied write/rename on `.syncthing.*.tmp` due to read-only ownership, POSIX `chmod` mismatch, or an exclusive Windows file handle. | Expand the folder card in the Web GUI and click the **Failed Items** link to read the per-file OS error. | Grant read/write ownership to the Syncthing service user, close locking Windows apps, or enable **Ignore Permissions** (`ignorePerms="true"`) on FAT/SMB shares. |
| Folder status reads `Local Additions` | Folder Mode (`receiveonly`) | Files were created, edited, or deleted directly on a mirror configured as **Receive Only**. | Expand the folder card on the mirror and inspect **Locally Changed Items**. | Copy out any local edits you want to save elsewhere, then select **Revert Local Changes** to restore exact parity with upstream peers. |
| Master folder shows `Out of Sync` and **Override Changes** button | Folder Mode (`sendonly`) | A downstream `Send & Receive` peer modified or deleted files tracked by a **Send Only** master node. | Expand the master's folder card and click **Out of Sync Items** to review which peer diverged. | If the master's disk is authoritative, select **Override Changes** on the master (overwrites/deletes diverging peer files). Otherwise temporarily switch master to **Send & Receive** to pull peer updates. |
| Remote peer stays `Disconnected` on same LAN | Firewall / Discovery | Host firewall (`ufw`, Windows Defender Firewall, `nftables`) or guest Wi-Fi client isolation blocks `22000/TCP`, `22000/UDP`, or `21027/UDP`. | Test reachability from peer: `nc -zv <peer-lan-ip> 22000` (Linux/macOS) or `Test-NetConnection <peer-lan-ip> -Port 22000` (PowerShell). | Open `22000/TCP`, `22000/UDP`, and `21027/UDP` on both hosts, or set explicit `<address>tcp://192.168.x.y:22000</address>` under **Edit Device** > **Addresses**. |
| Peer connected via `Relay` with throughput `< 1 MiB/s` | NAT / Port Forwarding | Symmetric NAT or carrier-grade NAT prevented direct TCP and `QUIC` (`22000/UDP`) connections, forcing encrypted traffic through a rate-limited community relay. | Hover over **Address** under the expanded **Remote Devices** entry to confirm connection type (`Relay (WAN)` vs. `TCP` / `QUIC`). | Forward `22000/TCP` and `22000/UDP` on at least one peer's router (or enable UPnP), or connect peers over a WireGuard/Tailscale overlay IP. |
| Folder stops pulling with `insufficient space` | Disk Quota Guard | Available disk space on the folder's partition dropped below **Min Disk Free** (`<minDiskFree>`, default `1%`) or home DB disk space fell below threshold. | Run `df -h <folder-path>` and inspect **Edit Folder** > **Advanced** > **Min Disk Free**. | Free disk space (for example, prune old `.stversions/` archives) or lower **Min Disk Free** if `1%` of a multi-terabyte array is unnecessarily large. |
| Browser shows `Host check error` when opening Web GUI | GUI Security | Browser accessed the Web GUI via a non-localhost DNS name or reverse proxy that did not pass `Host: localhost` or match the configured `<address>`. | Inspect the browser URL bar and any Nginx/Caddy reverse-proxy `Host` header forwarding rules. | Access via [SSH tunnel at `127.0.0.1`](../how-to/remote-gui-ssh.md), set `<gui><address>` to the specific bound IP with TLS + auth, or configure the reverse proxy to set `Host: localhost`. |
| Directory deletion fails because ignored junk files remain inside | `.stignore` Rules | Remote peer deleted a directory, but the local directory still contains ignored OS junk (such as `.DS_Store` or `Thumbs.db`) lacking the `(?d)` prefix. | List hidden files inside the unremoved directory (`ls -la <dir>`). | Prefix disposable ignore patterns with `(?d)` (for example, `(?d).DS_Store` and `(?d)(?i)thumbs.db`) in [`.stignore`](../how-to/ignore-patterns.md). |

---

## 2. Step-by-Step Repair Recipes

### Recipe A: Permanently Raise Linux `inotify` Watch Limits

When watching folders containing tens of thousands of subdirectories (such as software monorepos), raise `fs.inotify.max_user_watches` persistently:

1. Write a dedicated `sysctl` drop-in file:

    ```bash
    echo "fs.inotify.max_user_watches=204800" | sudo tee /etc/sysctl.d/90-syncthing.conf
    ```

2. Reload kernel parameters immediately without rebooting:

    ```bash
    sudo sysctl --system
    ```

3. Verify the active kernel limit reads `204800`, then select **Actions** > **Restart** (or click **Rescan**) in the Syncthing Web GUI:

    ```bash
    cat /proc/sys/fs/inotify/max_user_watches
    ```

### Recipe B: Safely Recover from `folder marker missing`

!!! danger "Never Recreate `.stfolder` on an Empty Unmounted Mountpoint"
    If `/mnt/external-drive/Sync` unmounted and now points to an empty root-filesystem directory, creating `.stfolder` inside that empty directory tells Syncthing that **you intentionally deleted every file in the folder**, propagating mass deletions to every `Send & Receive` peer!

1. Confirm your storage volume is mounted and populated with your expected files:

    ```bash
    ls -la /mnt/external-drive/Sync
    ```

2. Only after confirming your synchronized files are visible on disk, recreate `.stfolder` if an external cleanup utility removed it:

    ```bash
    mkdir /mnt/external-drive/Sync/.stfolder
    ```

3. Return to the Web GUI and select **Rescan** on the affected folder.

### Recipe C: Locate All `.sync-conflict-*` Files Across a Shared Tree

Run a quick recursive search before resolving conflicts so stale conflict files do not accumulate across subdirectories:

=== "Linux / macOS"

    ```bash
    find ~/Sync -name "*.sync-conflict-*" -type f
    ```

=== "Windows (PowerShell)"

    ```powershell
    Get-ChildItem -Path "$HOME\Sync" -Recurse -Filter "*.sync-conflict-*" -File
    ```
