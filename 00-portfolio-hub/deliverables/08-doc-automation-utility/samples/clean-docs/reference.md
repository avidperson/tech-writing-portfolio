# Configuration Reference

Complete environment variable specification for the webhook listener daemon.

## Environment Variables

| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `WEBHOOK_PORT` | `int` | `8443` | Local TCP port bound by the HTTPS listener. |
| `WEBHOOK_SECRET` | `string` | Required | Shared secret used for HMAC-SHA256 verification. |

## Related Guides

Follow the [Webhook Delivery Quickstart](./guide.md#verify-signature-headers) to test signature validation end to end.
