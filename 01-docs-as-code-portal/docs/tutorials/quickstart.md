# Quickstart: Pair & Sync Two Devices

In this tutorial, you will start Syncthing on two computers, verify and exchange their cryptographic **Device ID** strings, share a synchronized directory between them, and confirm live bidirectional file replication.

## What You Need

- Two machines (**Device A** and **Device B**) connected to the same local network or the internet.
- The `syncthing` binary installed on both machines (`v1.27+` or `v2.x`). Check installation with `syncthing --version`.
- A modern web browser on each machine (or an SSH port-forwarding session if **Device B** is a headless server—see [Tunnel Remote GUI Over SSH](../how-to/remote-gui-ssh.md)).

---

## Step 1: Launch Syncthing and Open the Web GUI

1. Open a terminal on **Device A** and start Syncthing:

    ```bash
    syncthing
    ```

    On first launch, Syncthing generates a TLS certificate pair (`cert.pem` and `key.pem`), creates `config.xml`, initializes a default `~/Sync` folder (containing a `.stfolder` marker), and starts the local Web GUI on `127.0.0.1:8384`.

2. Repeat the same command on **Device B**:

    ```bash
    syncthing
    ```

3. Open `http://127.0.0.1:8384` in a browser on each device.
4. If prompted by the yellow security notice to protect the administrative interface, select **Settings** (or **Actions** > **Settings** > **GUI**), enter a **GUI Authentication User** and **GUI Authentication Password**, and select **Save**.

---

## Step 2: Inspect and Exchange Device IDs

Every Syncthing node identifies itself by a 56-character **Device ID** grouped into eight 7-character blocks (for example, `MFZWI3D-BONSGYC-YLTMRWG-C43ENR5-QXGZDMM-FZWI3DP-BONSGYY-LTMRWAD`).

1. On **Device B**, obtain its **Device ID** from either the Web GUI or the command line:
    - **Web GUI:** Select **Actions** > **Show ID** in the upper-right corner and copy the text string.
    - **CLI:** Run the following command in a terminal on **Device B**:

        ```bash
        syncthing device-id
        ```

2. Switch to the Web GUI on **Device A** (`http://127.0.0.1:8384`) and select **Add Remote Device** at the bottom right under **Remote Devices**.
3. In the **Add Device** dialog under the **General** tab:
    - Paste **Device B**'s identifier into **Device ID** (or select it if local discovery already lists it under nearby devices).
    - Enter a recognizable label in **Device Name** (such as `Workstation-B`).
4. Select **Save**. **Device B** now appears under **Remote Devices** on **Device A** with status `Disconnected` (or `Connecting`).
5. Switch to the Web GUI on **Device B**. A banner appears at the top of the page announcing that **Device A** wants to connect.
6. Verify that the first and last 7-character groups of the displayed **Device ID** match **Device A** (`Actions` > `Show ID` on **Device A**), select **Add Device**, enter a **Device Name** (such as `Laptop-A`), and select **Save**.

Within a few seconds, both devices complete a mutual TLS handshake over port `22000` and display status `Connected (Unused)` under **Remote Devices**.

---

## Step 3: Share a Synchronized Folder

Connecting two devices establishes an encrypted channel, but zero files transfer until both devices share a common **Folder ID**.

1. On **Device A**, create a dedicated test directory and seed a verification file:

    === "Linux / macOS"

        ```bash
        mkdir -p ~/syncthing-quickstart
        echo "Synced from Device A" > ~/syncthing-quickstart/hello.txt
        ```

    === "Windows (PowerShell)"

        ```powershell
        New-Item -ItemType Directory -Force "$HOME\syncthing-quickstart"
        Set-Content -Path "$HOME\syncthing-quickstart\hello.txt" -Value "Synced from Device A"
        ```

2. In the **Device A** Web GUI, select **Add Folder** under **Folders**.
3. Configure the **General** tab:
    - **Folder Label:** `Quickstart Notes`
    - **Folder ID:** `quickstart-notes` (replace the auto-generated random ID if you prefer a readable identifier; this exact string must match on **Device B**).
    - **Folder Path:** `~/syncthing-quickstart` (or `C:\Users\<YourUser>\syncthing-quickstart` on Windows).
4. Switch to the **Sharing** tab, check the box next to `Workstation-B`, and select **Save**.
5. Switch to the **Device B** Web GUI. A new banner prompts that `Laptop-A` wants to share folder `Quickstart Notes` (`quickstart-notes`).
6. Select **Add** in the banner, verify the local **Folder Path** where **Device B** should store the files (for example, `~/syncthing-quickstart`), and select **Save**.

---

## Step 4: Verify Bidirectional Synchronization

1. Observe the `Quickstart Notes` card on both Web GUIs. Once initial scanning and block transfer finish, both cards display a green `Up to Date` badge.
2. On **Device B**, inspect the synchronized file and append a new line:

    === "Linux / macOS"

        ```bash
        cat ~/syncthing-quickstart/hello.txt
        echo "Updated on Device B" >> ~/syncthing-quickstart/hello.txt
        ```

    === "Windows (PowerShell)"

        ```powershell
        Get-Content "$HOME\syncthing-quickstart\hello.txt"
        Add-Content -Path "$HOME\syncthing-quickstart\hello.txt" -Value "Updated on Device B"
        ```

3. Wait approximately 10 seconds (the default `fsWatcherDelayS` filesystem watcher batching delay), then read `hello.txt` on **Device A**:

    === "Linux / macOS"

        ```bash
        cat ~/syncthing-quickstart/hello.txt
        ```

    === "Windows (PowerShell)"

        ```powershell
        Get-Content "$HOME\syncthing-quickstart\hello.txt"
        ```

    Confirm the output displays both `Synced from Device A` and `Updated on Device B`.

---

## Next Steps

- Exclude dependency caches and OS metadata files by following [Exclude Files with `.stignore`](../how-to/ignore-patterns.md).
- Protect your shared folder against accidental overwrites or deletions in [Configure File Versioning](../how-to/file-versioning.md).
- Review port and path defaults in [Configuration & Paths Reference](../reference/configuration.md).
