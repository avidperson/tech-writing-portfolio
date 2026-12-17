# Syncthing Ignore Patterns and Versioning Guide

> **Audit Baseline Notice:** This document is an unedited baseline AI-generated draft preserved verbatim for technical fact-checking and editorial restructuring. Do **not** use the commands, syntax examples, or XML snippets below in production; see [`02-audit-comparison.md`](./02-audit-comparison.md) for the complete defect ledger and [`03-final-retrieval-ready-guide.md`](./03-final-retrieval-ready-guide.md) for the verified guide.

## Overview

Syncthing makes it effortless to keep folders synchronized across all your devices with bulletproof reliability. However, you usually do not want to sync temporary build folders, logs, or operating system junk files, and you also want automatic backups whenever someone edits or deletes an important document. By combining ignore patterns with folder versioning, you can seamlessly exclude noisy files while maintaining a complete local safety net for every save.

## Configuration

To exclude files from synchronization, open the Syncthing Web UI and navigate to **Settings** > **Sync Rules** > **Exclusions** for your folder, or create a `.stignore` file in the root directory of your synced folder. Once you save this file on one device, Syncthing automatically synchronizes `.stignore` to every connected peer so the entire cluster shares the exact same exclusions without extra work.

Just like `.gitignore`, you can add comments using `#` and put inline notes at the end of a line. If you want to exclude a broad pattern like environment files while keeping one template synced, place the broad rule first and override it below with `!`. You can also combine the delete-if-empty and case-insensitive flags together into `(?di)` so OS junk files never block folder removal:

```text
# Ignore dependency caches and logs
node_modules/
*.log // temporary application logs

# Ignore all environment files except the example template
*.env
!.env.example

# Ignore OS metadata case-insensitively and allow deletion
(?di).DS_Store
(?di)thumbs.db
```

After saving it, you should verify your pattern syntax from the terminal by running:

```bash
syncthing --validate-ignore ~/Sync/.stignore
```

If you need to inspect global defaults first, Syncthing stores `config.xml` in `/etc/syncthing/config.xml` on Linux and `C:\ProgramData\Syncthing\config.xml` on Windows.

## More Options

To protect your data against accidental overwrites and deletions, open **Folder Options** > **Backup History** > **Retention Mode** in the Web UI, or activate it directly from the command line:

```bash
syncthing versioning --enable staggered --folder default
```

When enabled, this feature automatically backs up every local save and local deletion on the machine where you edit files, so even if you delete a file on your laptop while offline, Syncthing immediately saves a copy for you. Old revisions are archived into a hidden `.syncthing-versions/` folder inside your synced directory using numbered filenames such as `report.md.v1` and `report.md.bak`.

Syncthing supports four modes: Trash Can, Simple, Staggered, and External. For Staggered retention, you can configure a 365-day retention window directly inside `config.xml` by setting `maxAge` to `365`:

```xml
<versioning type="staggered">
    <param key="maxAge" val="365"/>
</versioning>
```

For advanced pipelines, External versioning lets you point to a custom backup script using `{folder}` and `{file}` placeholders:

```text
/usr/local/bin/backup-hook.sh {folder} {file}
```

Your script simply copies the file to your backup storage, and Syncthing deletes the original file automatically after your script exits cleanly. Together, these settings keep every synced folder clean and safe across all devices.
