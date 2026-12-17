# Configure File Versioning

Enable automatic file versioning on a synchronized folder so Syncthing archives older copies of files before applying incoming **remote** modifications or deletions.

!!! important "Versioning Triggers on Remote Changes Only"
    Syncthing archives a file into `.stversions/` **only** when that file is overwritten or deleted by an update arriving from a **remote device**. Modifying or deleting a file directly on **Device A** does not archive a copy on **Device A**, though **Device B** (if file versioning is enabled on **Device B**) archives its prior copy before applying **Device A**'s change. Enable versioning on every peer—or on a dedicated backup peer—for complete coverage.

## Prerequisites

- An existing shared folder in Syncthing (`Send & Receive` or `Receive Only`).
- Sufficient free disk space on the local volume to hold archived revisions inside `.stversions/` (verify your **Min Disk Free** threshold under **Edit Folder** > **Advanced**).

---

## Choose a Versioning Strategy

All built-in strategies store archived files under `.stversions/` inside the synced folder root by default (automatically excluded from synchronization), unless you override **Versions Path**.

| Strategy | Retention Logic | Key Parameters | Best Operational Fit |
| :--- | :--- | :--- | :--- |
| **Trash Can File Versioning** | Moves replaced or deleted files into `.stversions/` using their exact original relative path (overwriting any prior archived copy of the same path). | **Clean out after** (`cleanoutDays`, default `0` = never purge; e.g., `30` days) | Protecting against accidental file deletions without storing multiple timestamped duplicates. |
| **Simple File Versioning** | Appends a `~YYYYMMDD-HHMMSS` timestamp before the file extension and retains up to *N* historical copies per file. | **Keep Versions** (`keep`, default `5`), **Clean out after** (`cleanoutDays`) | Active source or document directories where rolling back 3–10 recent saves is sufficient. |
| **Staggered File Versioning** | Retains snapshots at decaying intervals: up to 1 per 30 seconds (first hour), 1 per hour (first day), 1 per day (first 30 days), and 1 per week until **Maximum Age**. | **Maximum Age** (`maxAge`, default `365` days; `0` = keep forever), **Versions Path** | Dedicated NAS or backup servers requiring point-in-time recovery across weeks or months. |
| **External File Versioning** | Executes a user-supplied script or binary before replacing/deleting each file, passing the folder path and relative file path as arguments. | **Command** (`command`, using `%FOLDER_PATH%` and `%FILE_PATH%` placeholders) | Custom archival pipelines (such as moving displaced files to object storage or compressed tarballs). |

---

## Procedure

1. Open the Syncthing Web GUI (`http://127.0.0.1:8384`), expand the target folder under **Folders**, and select **Edit**.
2. Select the **File Versioning** tab.
3. Open the **File Versioning** dropdown and choose your strategy (for example, **Staggered File Versioning** for a workstation or NAS backup node):
    - For **Trash Can File Versioning**: enter `30` in **Clean out after** to purge deleted items older than 30 days.
    - For **Simple File Versioning**: enter `10` in **Keep Versions** and `90` in **Clean out after**.
    - For **Staggered File Versioning**: set **Maximum Age** to `180` (days) and optionally set **Versions Path** to an external archive directory outside the synced tree (such as `/var/backups/syncthing-versions/docs`).
    - For **External File Versioning**: specify an executable path and placeholders in **Command**:

        ```text
        /usr/local/bin/archive-syncthing-version.sh %FOLDER_PATH% %FILE_PATH%
        ```

        *(Inside external scripts, `%FOLDER_PATH%` expands to the absolute root of the shared folder and `%FILE_PATH%` expands to the file's path relative to `%FOLDER_PATH%`; your script must remove or move the original file from `%FOLDER_PATH%/%FILE_PATH%` before exiting with code `0`.)*

4. Select **Save**.

---

## Verification & Restoring an Archived Version

1. On a **remote** peer sharing the same folder, modify an existing synced text file and wait for synchronization to finish (`Up to Date`).
2. On the local device where you enabled versioning, either inspect `.stversions/` on disk or restore directly from the Web GUI:
    - Expand the folder card in the Web GUI and select **Versions** (visible whenever `.stversions/` contains archived items).
    - Browse to the archived file timestamp, select **Restore**, and confirm the prompt to move the archived revision back to its active path.
3. Alternatively, check the `.stversions` directory from the terminal:

    ```bash
    ls -la ~/syncthing-quickstart/.stversions/
    ```

    Confirm timestamped files (such as `hello~20261212-093015.txt` under Simple or Staggered versioning) appear inside `.stversions/`.

## Rollback / Next Steps

- **Rollback:** Open **Edit** > **File Versioning**, select **No File Versioning**, select **Save**, and manually delete `.stversions/` if you want to reclaim disk space immediately.
- **Related Reference:** Review `<versioning>` XML configuration syntax in [Configuration & Paths Reference](../reference/configuration.md).
