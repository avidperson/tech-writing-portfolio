# Editorial Style Guide & Authoring Templates

Use these rules and templates for every topic in the Syncthing Operations & Administration Portal.

## 1. Voice, Formatting & Terminology Standards

- **Voice & Sentence Length:** Write in active voice and present tense (`Syncthing encrypts blocks with TLS`, not `Blocks are encrypted`). Address the reader directly with imperative verbs in task steps (`Select **Save**`, not `You should click on the Save button`). Limit each numbered step to one primary action and at most 25 words.
- **Factual Verification:** Verify every CLI subcommand, flag, XML element, port number, file path, and Web GUI label against official `docs.syncthing.net` documentation. Never use promotional superlatives or placeholder text.
- **Inline Formatting Rules:**

| Element Type | Convention | Correct Example |
| :--- | :--- | :--- |
| **Web GUI labels, buttons, tabs, dialogs** | **Bold** matching exact UI casing | Select **Actions** > **Settings** > **GUI**. |
| **CLI commands, flags, env vars, exit codes** | `Monospace` | Run `syncthing paths` or pass `--no-browser`. |
| **File paths, directories, XML elements/attrs** | `Monospace` | Edit `config.xml` or inspect `.stfolder` and `<folder type="sendonly">`. |
| **Ports, protocols, status strings** | `Monospace` for literals | Allow `22000/TCP` and verify status reads `Up to Date`. |

- **Domain Terminology:** Use **Device ID** (never *Node Key*), **Folder ID** for the shared machine identifier vs. **Folder Label** for the local display name, **Block Exchange Protocol (BEP)** on first mention (`BEP` thereafter), and distinguish local-only `.stignore` files from synchronized folder contents.
- **Admonitions:** Reserve `!!! danger` and `!!! warning` strictly for irreversible data-loss actions (such as clicking **Override Changes** or **Revert Local Changes**) or security exposures (such as binding the Web GUI to `0.0.0.0:8384` without TLS and credentials). Use `!!! note` and `!!! tip` sparingly for operational context.

---

## 2. Blank Task (How-To Guide) Markdown Template

Copy this structure when creating a new task guide under `docs/how-to/`:

````markdown
# <Imperative Verb Phrase Describing the Task Goal>

<One- to two-sentence summary stating what this procedure accomplishes and when an operator should use it.>

## Prerequisites

- <Required Syncthing instance state, version, or access level, e.g., running Syncthing instance accessible at `http://127.0.0.1:8384`.>
- <Required network, SSH, or filesystem permission precondition.>

## Procedure

1. <First imperative action naming the exact **UI Element** or `command` to execute.>

    ```bash
    <exact-verified-command --flag="value">
    ```

2. <Second imperative action with expected intermediate response.>
3. <Final imperative action to save or apply the configuration.>

## Verification

1. <Imperative check command or Web GUI inspection step.>
2. Confirm the output or status indicator matches `<expected-verified-state>`.

## Rollback / Next Steps

- **Rollback:** <Exact single-sentence instruction to revert the change safely.>
- **Related Reference:** See [<Reference Page Title>](../reference/<target>.md) for complete parameter definitions.
````

---

## 3. Blank Reference Markdown Template

Copy this structure when creating a new technical reference topic under `docs/reference/`:

````markdown
# <Component or Interface Name> Reference

<One- to two-sentence factual scope statement identifying the binary, configuration file, or subsystem covered.>

## Synopsis / Location

```text
<canonical command synopsis or OS path pattern>
```

## Parameters & Options

| Name / Attribute | Type | Default | Scope / Required | Description |
| :--- | :--- | :--- | :--- | :--- |
| `<flag-or-key>` | `<string \| int \| bool>` | `<default-value>` | `<Global \| Folder \| Optional>` | <Concise factual behavior statement in present tense.> |

## Canonical Example

```xml
<!-- Minimal valid configuration or invocation example -->
<element attribute="verified-value" />
```

## Constraints & Exit / Status Codes

| Code / State | Meaning | Operational Trigger |
| :--- | :--- | :--- |
| `<code-or-state>` | <Short definition> | <Condition that produces this code or state.> |
````
