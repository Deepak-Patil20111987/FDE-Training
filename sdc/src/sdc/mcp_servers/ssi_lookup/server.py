"""Read-only SSI lookup MCP server (increment 2.7).

SSI data is classified confidential, so account numbers are masked before they leave this server.
Run over stdio: uv run python -m sdc.mcp_servers.ssi_lookup.server
"""

from typing import Any

from mcp.server.mcpserver import MCPServer

from sdc.data import load_ssi
from sdc.guardrails import redact

mcp = MCPServer(
    "ssi-lookup",
    instructions="Read-only standing settlement instructions per counterparty. Cannot change SSIs.",
)


@mcp.tool()
def get_ssi(counterparty_id: str) -> dict[str, Any]:
    """Return the standing settlement instructions held for a counterparty ID, for example 'CP-001'.

    Fields: counterparty_id, name, custodian_bic, place_of_settlement, account (masked to the last
    4 digits), last_updated. Returns {"error": "not_found"} if the counterparty is unknown.
    Use this to check whether the firm's SSI matches the one on the counterparty confirmation.
    """
    ssi = load_ssi().get(counterparty_id)
    if ssi is None:
        return {"error": "not_found", "counterparty_id": counterparty_id}
    return {**ssi, "account": redact(ssi["account"])}


if __name__ == "__main__":
    mcp.run()
