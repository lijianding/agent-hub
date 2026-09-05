# PMIS MCP for Codex

This wrapper starts a local `stdio` bridge for the remote PMIS MCP endpoint.

Behavior:
- Reads `~/.draft-manager/auth.json` for a cached `accessToken`.
- Refreshes the token via `PMIS_USER_CODE` and `PMIS_PASSWORD` when the cached token is missing or near expiry.
- Launches `mcp-remote` so Codex can use the remote HTTP MCP server through a local `stdio` transport.
