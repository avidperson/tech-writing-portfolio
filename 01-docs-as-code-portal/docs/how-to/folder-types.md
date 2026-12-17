# Enforce Folder Sync Modes

Configure per-device folder modes (**Send Only**, **Receive Only**, or **Receive Encrypted**) to enforce one-way publishing mirrors or store encrypted off-site backups on untrusted infrastructure.

## Folder Mode Comparison

Folder modes apply **per device**, not globally across the cluster. A primary server can treat folder `prod-assets` as **Send Only** while three downstream edge nodes configure the same `prod-assets` **Folder ID** as **Receive Only**.

| Folder Type (`config.xml` `type`) | Outbound Local Edits | Inbound Remote Edits | Operator Recovery Action | Typical Topology |
| :--- | :--- | :--- | :--- | :--- |
| **Send & Receive** (`sendreceive`) | Published to all peers | Applied locally | Automatic merge or `.sync-conflict-*` | Bidirectional workstation & laptop sync |
| **Send Only** (`sendonly`) | Published to all peers | **Ignored** locally (`Out of Sync` displayed) | **Override Changes** (forces local state onto peers) | Master publishing server or authoritative photo source |
| **Receive Only** (`receiveonly`) | **Kept local only** (`Local Additions` displayed) | Applied locally | **Revert Local Changes** (discards local edits/deletions) | Read-only edge mirrors & downstream backup replicas |
| **Receive Encrypted** (`receiveencrypted`) | Never originates cleartext edits | Stores `AES`/`XChaCha20` ciphertext blocks & obfuscated paths | Decrypt offline with `syncthing decrypt` | Untrusted cloud VMs or borrowed off-site NAS hardware |

---

## Prerequisites

- Syncthing running on both the source device and destination peer, paired via verified **Device ID** strings.
- A recent backup or confirmed understanding of which peer holds the authoritative copy before clicking **Override Changes** or **Revert Local Changes**.

---

## Procedure 1: Configure a One-Way Master-to-Mirror Pair (`Send Only` → `Receive Only`)

1. On the **authoritative source** (**Device A**), open the Web GUI (`http://127.0.0.1:8384`), expand the target folder, and select **Edit**.
2. On the **General** tab, open the **Folder Type** dropdown, select **Send Only**, and select **Save**.
3. On the **downstream mirror** (**Device B**), expand the matching folder, select **Edit**, set **Folder Type** under **General** to **Receive Only**, and select **Save**.

!!! danger "Destructive Recovery Buttons: Override vs. Revert"
    - On a **Send Only** device, if a remote peer modifies or deletes a file, the master displays **Override Changes**. Selecting **Override Changes** instructs remote peers to **discard their changes and mirror the master's exact disk state** (including deleting files on peers that do not exist on the master).
    - On a **Receive Only** device, if someone modifies or deletes a file locally on the mirror, the folder displays `Local Additions` and reveals **Revert Local Changes**. Selecting **Revert Local Changes** permanently **deletes locally added files and restores modified/deleted files** to match the upstream cluster.

---

## Procedure 2: Replicate Encrypted Data to an Untrusted Peer (`Receive Encrypted`)

Use this workflow when **Device B** (such as a cloud VPS or shared off-site NAS) should store and relay your data without ever possessing the plaintext decryption key.

1. On your **trusted device** (**Device A**), open **Edit** on the folder you want to protect and switch to the **Sharing** tab.
2. Check the box next to the untrusted remote peer (**Device B**), enter a strong passphrase (at least 20 random characters) in the **Encryption Password** field next to that peer, and select **Save**.

    !!! warning "Store the Encryption Password in Your Password Manager"
        Syncthing derives encryption keys deterministically from the **Folder ID** and **Encryption Password**. If all trusted peers fail and you lose this password, ciphertext stored on the untrusted node cannot be decrypted.

3. Switch to the Web GUI on the **untrusted peer** (**Device B**) and accept the incoming folder share banner.
4. Confirm that **Device B** automatically sets **Folder Type** to **Receive Encrypted** (locked automatically because **Device A** supplied encrypted metadata) and select **Save**.

---

## Verification

- **For `Send Only` / `Receive Only`:** Create a test file `local-only.txt` on the **Receive Only** mirror. Confirm the mirror's folder status changes to `Local Additions`, `local-only.txt` does **not** propagate to the **Send Only** master, and clicking **Revert Local Changes** on the mirror removes `local-only.txt` and restores `Up to Date`.
- **For `Receive Encrypted`:** Inspect the synced directory on the untrusted server:

    ```bash
    ls -la /srv/syncthing-encrypted/
    ```

    Confirm the directory contains a `.stfolder` marker, an informational `syncthing-encryption_password_is_...` marker directory tree (`*.syncthing-enc`), and zero plaintext filenames. To verify offline recovery on a trusted machine, run:

    ```bash
    syncthing decrypt --to /tmp/recovered-copy --password "<your-encryption-password>" /path/to/encrypted-folder
    ```

## Rollback / Next Steps

- **Rollback (`Send Only` / `Receive Only`):** Open **Edit** > **General**, change **Folder Type** back to **Send & Receive**, and select **Save**. (Note: **Receive Encrypted** folders cannot switch directly to **Send & Receive** in place because disk contents are encrypted; remove the folder on the untrusted peer, clear the **Encryption Password** under **Sharing** on the trusted peer, and share a fresh folder path.)
- **Related Reference:** See `syncthing decrypt` flags in [CLI Commands & Flags Reference](../reference/cli.md).
