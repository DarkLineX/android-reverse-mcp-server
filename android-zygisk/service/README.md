# AndroidMcp Service Layer

The service layer owns request validation, root capability policy, state collection and audit logging.

The initial transport contract is JSON:

```json
{
  "method": "app.get_package_info",
  "params": {
    "package": "com.example"
  }
}
```

Every response must be a JSON object with `ok: true` or `ok: false`.
