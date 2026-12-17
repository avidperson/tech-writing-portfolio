# Webhook Delivery Quickstart

Configure a local listener and verify HMAC-SHA256 webhook signatures before deploying your endpoint.

## Prerequisites

Review the environment variables in the [Configuration Reference](./reference.md#environment-variables) and the DITA administration procedure in [Install Listener Agent](./topic-install.dita#install_agent).

### Network Requirements

Allow inbound HTTPS requests on TCP port `8443` from the webhook dispatcher subnet.

## Verify Signature Headers

Jump back to [Prerequisites](#prerequisites) if your signing secret is not yet configured.
