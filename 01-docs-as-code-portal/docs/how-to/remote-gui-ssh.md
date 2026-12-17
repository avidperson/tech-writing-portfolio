# Tunnel Remote GUI Over SSH

Administer a headless server's Syncthing Web GUI from your local workstation using SSH local port forwarding (`ssh -L`) while keeping the remote Web GUI safely bound to `127.0.0.1:8384`.

!!! danger "Avoid Exposing `0.0.0.0:8384` Without Authentication and TLS"
    Changing `<address>` under `<gui>` to `0.0.0.0:8384` exposes full filesystem sharing controls to every host able to reach TCP port `8384`. Tunneling `127.0.0.1:8384` over SSH requires zero inbound firewall exceptions for port `8384` and authenticates operators through existing SSH keys.

## Prerequisites

- SSH key or password access to the remote host running Syncthing (`user@remote-host`).
- Syncthing running on the remote host with its default GUI listener (`127.0.0.1:8384`).
- OpenSSH client (`ssh`) installed on your local Linux, macOS, or Windows workstation.

---

## Procedure

### Step 1: Verify Syncthing Is Running on the Remote Loopback Interface

1. Connect to the remote server over SSH:

    ```bash
    ssh user@remote-host.example.com
    ```

2. If Syncthing is not yet managed by `systemd`, start it without launching a server browser:

    ```bash
    syncthing serve --no-browser
    ```

    *(On Linux distributions using `systemd` user or system units, verify service health with `systemctl --user status syncthing.service` or `sudo systemctl status syncthing@user.service`.)*

3. Confirm the Web GUI listens strictly on `127.0.0.1:8384`:

    ```bash
    syncthing cli show gui
    ```

### Step 2: Open an Local SSH Port-Forwarding Tunnel

Because your local workstation may already run its own Syncthing Web GUI on `127.0.0.1:8384`, map a distinct local port—such as `9384`—to the remote server's `127.0.0.1:8384` socket.

1. Run the following command on your **local workstation**:

    ```bash
    ssh -N -L 127.0.0.1:9384:127.0.0.1:8384 user@remote-host.example.com
    ```

    | Flag / Argument | Purpose |
    | :--- | :--- |
    | `-N` | Holds the tunnel open without executing an interactive remote shell. |
    | `-L 127.0.0.1:9384:127.0.0.1:8384` | Binds port `9384` on your local loopback interface only and forwards traffic through SSH to `127.0.0.1:8384` on the remote host. |

2. Keep this terminal window open while administering the remote node.

### Step 3: Open the Tunneled Web GUI and Enable GUI Credentials

1. On your local workstation, open `http://127.0.0.1:9384` (or `https://127.0.0.1:9384` if `tls="true"` is enabled on the remote `<gui>` block and accept the self-signed certificate prompt).
2. Confirm the top-right hostname label in the Web GUI displays the **remote server's hostname**, distinguishing it from your local `http://127.0.0.1:8384` tab.
3. Even on loopback, set a dedicated GUI login in case another local user account exists on the remote server: select **Actions** > **Settings** > **GUI**, fill in **GUI Authentication User** and **GUI Authentication Password**, check **Use HTTPS for GUI**, and select **Save**.

---

## Optional: Persist the Tunnel in `~/.ssh/config`

Add a reusable host alias to `~/.ssh/config` on your workstation so `ssh syncthing-remote` automatically establishes the port forward:

```text
Host syncthing-remote
    HostName remote-host.example.com
    User user
    LocalForward 127.0.0.1:9384 127.0.0.1:8384
    ExitOnForwardFailure yes
```

---

## Verification

1. With the SSH tunnel active, visit `https://127.0.0.1:9384` (or `http://127.0.0.1:9384`) in your local browser and confirm the remote Syncthing dashboard loads without `Host check error` warnings.
2. Terminate the `ssh` process (`Ctrl+C`) and reload `https://127.0.0.1:9384` to verify connection refusal once the tunnel closes.

## Rollback / Next Steps

- **Rollback:** Press `Ctrl+C` in the local `ssh -N -L` terminal (or remove the `LocalForward` stanza from `~/.ssh/config`) to close port `9384` immediately.
- **Related Reference:** Review `<gui>` configuration keys in [Configuration & Paths Reference](../reference/configuration.md) and `syncthing generate --gui-user` options in [CLI Commands & Flags Reference](../reference/cli.md).
